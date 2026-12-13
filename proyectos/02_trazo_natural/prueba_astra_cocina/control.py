"""Comprobaciones en mm, sobre los vértices y sobre la planta de la barra."""
import cpu
from taller import np,nube,giro
from tinta import proyectar_caras
from escena import POSICIONES,CAMARAS
from fichas import MODULOS,firma
from itertools import combinations
import plancha,licuadora

def exigir(ok,m):
    if not ok: raise ValueError('FALLIDA. '+m)

def planta(paso,p):
    # Por columna, intervalo entre la cara más baja y la más alta.
    # Es una prueba conservadora, también cuenta el vacío dentro de una olla.
    capas={}
    for n,obj in p.items():
        pos,ang=POSICIONES[n]
        v=[((x@giro(ang)+pos)[:,[0,2,1]],f) for x,f,_ in obj.formas]
        a=np.vstack([x for x,_ in v])
        x,z=np.floor(a[:,:2].min(0)/paso).astype(int)
        u,w=np.ceil(a[:,:2].max(0)/paso).astype(int)+1
        forma=(w-z,u-x)
        arr=np.zeros(forma,np.float32)
        aba=np.zeros_like(arr)
        ids=np.zeros(forma,np.int16)
        for q,f in v:
            vv=q*[1/paso,1/paso,1]+[-x,-z,520]
            proyectar_caras(vv,f,1,arr,ids)
            vv[:,2]=1040-vv[:,2]
            proyectar_caras(vv,f,1,aba,ids)
        capas[n]=(x,z,u,w,arr-520,520-aba)
    cruces=[]
    for n,m in combinations(capas,2):
        a,b=capas[n],capas[m]
        x,z=max(a[0],b[0]),max(a[1],b[1])
        u,w=min(a[2],b[2]),min(a[3],b[3])
        if x>=u or z>=w: continue
        def leer(t):
            i,j=slice(z-t[1],w-t[1]),slice(x-t[0],u-t[0])
            return t[4][i,j],t[5][i,j]
        ah,al=leer(a)
        bh,bl=leer(b)
        d=np.minimum(ah,bh)-np.maximum(al,bl)
        if d.max()>.01:
            dz,dx=np.unravel_index(d.argmax(),d.shape)
            cruces.append([n,m,round(float(d.max()),3),int((x+dx)*paso),int((z+dz)*paso)])
    return cruces

def margen(p,cam):
    a,e=cam['ang']
    c,s=np.cos(np.radians(e)),np.sin(np.radians(e))
    m=giro(a)@np.array([[1.,0,0],[0,-c,-s],[0,-s,c]])
    pos,ang=POSICIONES[p[0]]
    v=(nube(p[1])@giro(ang)+pos-cam['centro'])@m
    q=v[:,:2]/(v[:,2,None]+cam['dist'])*cam['foco']+cam['despl']
    return round(float(np.min([960,540]-np.abs(q))),1)

def apoyos(p):
    res={}
    for n,o in p.items():
        q=nube(o)
        alt=float(q[:,1].min()+POSICIONES[n][0][1])
        res[n]=dict(apoyo_mm=round(alt,3),margenes_px=[margen((n,o),c) for c in CAMARAS])
    return res
if __name__=='__main__':
    from escena import piezas
    p=piezas()
    print(apoyos(p))
    print('Superposición',planta(.6,p))

def cable(p):
    v=np.diff(p,axis=0)
    a=np.linalg.norm(v,axis=1)
    t=v/a[:,None]
    grados=np.degrees(np.arccos(np.clip((t[1:]*t[:-1]).sum(1),-1,1)))
    exigir(np.isfinite(grados).all() and grados.max()<7,'Quiebre en el cable')
    return dict(largo_eje_mm=round(float(a.sum()),2),paso_max_mm=round(float(a.max()),3),
                giro_max_grados=round(float(grados.max()),3),muestras=len(p))

def medir(p,modelos):
    import os
    exigir(os.environ.get('CUDA_VISIBLE_DEVICES')=='-1','CUDA')
    for n,o in modelos.items():
        exigir(np.isfinite(nube(o)).all() and abs(nube(o)[:,1].min())<1.e-6,n+' sin apoyo')
        exigir(all(np.isfinite(t[0]).all() for t in o.lineas),'Coordenada de trazo inválida')
        if n!='plancha':
            exigir(firma(p[n])==firma(o),'Pieza de la escena diferente de '+n)
    exigir(abs(nube(plancha.hierro())[:,1].min())<.001,'Talón de la plancha')
    import tabla
    v=nube(tabla.cuchillo())
    exigir(max(abs(v[v[:,0]<0,1].min()),abs(v[v[:,0]>0,1].min()))<.01,'Punta o mango sin apoyo')
    ocupacion=planta(.35,p)
    exigir(not ocupacion,'Superposición en la barra '+str(ocupacion))
    ap=apoyos(p)
    for n,v in ap.items():
        if n!='servilleta':
            exigir(abs(v['apoyo_mm']-dict(huevos=6,tortillas=4).get(n,0))<.001,'Apoyo '+n)
            exigir(min(v['margenes_px'])>8,'Recorte '+n)
        else:
            g=nube(p[n])+POSICIONES[n][0]
            exigir(g[g[:,2]>-376,1].min()>-.01,'Servilleta en la madera')
            exigir(np.any(abs(g[:,1])<1.e-6),'Servilleta sin apoyo')
        g=nube(p[n])@giro(POSICIONES[n][1])+POSICIONES[n][0]
        exigir(g[:,2].max()<440 and np.all(g[g[:,1]<=40,2]<414),'Objeto en zócalo '+n)
    from math import atan,degrees
    return dict(apoyos=ap,solapes_mm=ocupacion,paso_planta_mm=.35,
                campo_horizontal_grados=[round(2*degrees(atan(960/c['foco'])),2) for c in CAMARAS],
                cables=dict(licuadora=cable(licuadora.cable()),plancha=cable(plancha.cable())),
                centros_y_giros=POSICIONES,ajustes=CAMARAS)

def vidrio(sala):
    # La misma escena con y sin la pared del vaso. A resolución de trabajo,
    # toda muestra anterior debe permanecer igual de oscura o más oscura.
    from tinta import Dibujo,dibujar
    o=Dibujo()
    o.juntar(sala)
    i=o.materiales.index('cristal')
    del o.formas[i],o.materiales[i]
    datos=[]
    for c in CAMARAS:
        conf=dict(c,tam=(1920,1080),bruto=True,ss=2)
        con=dibujar(sala,**conf)
        sin=dibujar(o,**conf)
        menos=int((con>sin).sum())
        mas=int((con<sin).sum())
        exigir(menos==0 and mas>0,'El vidrio cortó el fondo')
        datos.append(dict(muestras_borradas=menos,muestras_anadidas=mas))
    return datos
