"""Tablas, herrajes y frentes comunes a los dos muebles. Medidas de dibujo en mm."""
from tinta import Dibujo, np, curva, aro, anillo, pi
from recamara import gauss, veta


def grano(o,x,y,z,largo,ancho=1,vertical=False,lado=0):
    # Pequeña desviación de la fibra en torno a un nudo de la tabla.
    def dib(q,r):
        if lado:
            return np.stack([x+0*q,y+q,z+r],axis=-1)
        return np.stack([x+r if vertical else x+q,y+q if vertical else y+r,z+0*q],axis=-1)
    for a,b,d,w in [(-.48,.43,10,1.46),(-.22,.35,-10,1.25),(-.34,.16,17,1.06)]:
        q=largo*np.linspace(a,b,86)
        r=ancho*(2.6*np.sin(q/51)+d*(.43+.84*gauss(q/(largo*.107))))
        o.trazo(dib(q,r),w,.33)
    for ini,fin,r in [(-.8,4.7,1),(2,6,.54)]:
        t=np.linspace(ini,fin,68)
        o.trazo(dib(largo*.061*np.cos(t)*r,ancho*r*(6*np.sin(t)+2.1*np.cos(t))),1.24,.23)


def estructura(o,ancho,fondo,h):
    # El frente de la caja está en -fondo/2. El travesaño se recorta por abajo.
    x0,z0=ancho/2-29,fondo/2-29
    for k in (-1,1):
        for s in (-1,1):
            def pata(p):
                t=np.clip((98-p[...,1]-h/2)/95,0,1)
                p[...,0]*=1-.2*t
                p[...,2]*=1-.18*t
                return p
            o.caja((k*x0,h/2,s*z0),(58,h,58),7,2.92,1.35,deformar=pata,div=10,bisel=4)
        o.caja((k*(x0+6),(h+99)/2,0),(28,h-99,fondo-99),4,2.27,1.33)
        for y,alto in [(116,68),(h-48,82)]:
            o.caja((k*(x0+17),y,0),(17,alto,fondo-112),4.5,2.12,1.17)
        if h>1000:
            o.caja((k*(x0+16),367,0),(16,49,fondo-112),4,1.98,1.18)
        if k<0:
            grano(o,k*(x0+20.3),h*.49,-44,442 if h>1000 else 231,.89,lado=k)
        else:
            veta(o,(k*(x0+20.3),h*.55,67),(0,1,0),(0,0,1),h*.31,2.36,1.31)
        veta(o,(k*(x0+20.3),h*.39,-119),(0,1,0),(0,0,1),h*.27,1.77,1.26)
        for dy in (113,h-63):
            o.trazo(aro((k*x0,dy,-fondo/2-.2),5.8,'z'),1.54,0)
    o.caja((0,(h+112)/2,fondo/2-15),(ancho-88,h-114,18),3,2.1,0)
    o.caja((0,135,0),(ancho-94,25,fondo-32),3,2.18,1.08)
    def delantal(p):
        x=p[...,0]
        u=(x/(ancho-112))*2
        curva=37*(1-u**8)+7*np.cos(u*2*pi)-5*np.cos(u*pi*3.4)
        p[...,1]+=curva*(.5-p[...,1]/88)
        return p
    o.caja((0,95,-fondo/2+22),(ancho-111,88,37),6,2.76,1.43,
           deformar=delantal,div=63)
    o.caja((0,138,-fondo/2+6),(ancho-110,19,31),5,2.28,1.29)
    # Perfil escalonado con un labio redondeado.
    o.caja((0,h+8.5,0),(ancho+25,23,fondo+33),9,2.13,0,bisel=4)
    o.caja((0,h+35,0),(ancho+58,36.5,fondo+68),17,2.96,1.45,bisel=9)
    o.caja((0,h-12,-fondo/2+16),(ancho-111,24,32),4,1.96,0)
    for x,l in ((-ancho*.46,ancho*.28),(ancho*.27,ancho*.13)):
        o.trazo([(x,h+29,-fondo/2-34.2),(x+l,h+29,-fondo/2-34.2)],1.24,.27)


def boton(o,x,y,z,r=13):
    # Latón torneado con roseta, cuello y cabeza.
    def frente(p):
        return np.stack([x+p[...,0],y+p[...,2],z-p[...,1]],axis=-1)
    o.torno(0,0,[(-1,r),(4,r),(6,r*.86),(8,r*.43),(17,r*.47),
                 (21,r*.96),(26,r),(31,r*.81),(33,r*.4)],2.22,
            [(2,1.27),(5,1.12)],36,frente)
    o.trazo(frente(aro((0,31.4,0),r*.67,'y',24,51,152)),1.21,.3)


def asa(o,x,y,z,caida=0):
    # Un asa suspendida en dos pivotes. Los soportes quedan detrás del arco.
    for k in [-1,1]:
        def frente(p):
            return np.stack([x+54*k+p[...,0],y+p[...,2],z-p[...,1]],axis=-1)
        o.torno(0,0,[(-1,13),(3,13),(6,10),(8,6),(20,6),(23,8),(26,6.4)],
                2.02,[(2,1.12)],32,frente)
    q=curva([(-54,0,-19),(-51,-16,-22),(-45,-26,-25),(-24,-29,-28),
             (0,-29,-30),(25,-29,-28),(46,-26,-25),(51,-13,-22),(54,0,-19)],76)
    q[:,2]+=caida*q[:,1]*.29
    q[:,1]*=1-.24*caida**2
    o.tubo(q+[x,y,z],4.5+1.96*gauss(q[:,0]/26),2.37,20,eje=(0,0,1))
    o.trazo(q[24:46]+[x,y+2,z-5.9],1.12,.36)


def cajon(o,x,y,z,w,h,abrir=0,semilla=0):
    # Corre hacia el observador. La pieza interior se une a las dos gualderas.
    f=z-abrir
    if abrir>0:
        for s in (-1,1):
            o.caja((x+s*(w/2-23),y-9,f+143),(16,h-36,254),3,1.86,1.32)
        o.caja((x,y-h/2+14,f+139),(w-31,12,246),3,1.96,0)
    o.caja((x,y,f+12),(w,h,24),8,2.74,1.56,bisel=7)
    def moldura(t):
        q=anillo(w-37,h-32,13,10,32)
        return np.c_[q[:,0]+x,y+q[:,1],f-t+0*q[:,0]]
    if h>=175:
        q=moldura(.2)
        o.trazo(np.vstack([q,q[0]]),1.21,0)
    if w>660:
        for s in (-1,1):
            asa(o,x+s*w*.244,y+12,f,.25*(s+semilla))
    else:
        boton(o,x,y,f,16)
    if semilla==1:
        grano(o,x+w*.062,y-h*.188,f-.22,222,.68)
    else:
        veta(o,(x-w*(.42-.088*semilla)+(113 if w>950 and semilla==2 else 0),y+h*(.277 if semilla%2 else -.27),f-.19),
             (1,0,0),(0,1,0),w*(.17+.033*semilla),1.53,1.28)
    if abrir:
        for j in (0,4,7,14):
            o.trazo([(x+w/2-38-j,y+h/2-2,f-.1),(x+w/2-45-j,y+h/2-12+j*.42,f-.1)],1.42,.13)
