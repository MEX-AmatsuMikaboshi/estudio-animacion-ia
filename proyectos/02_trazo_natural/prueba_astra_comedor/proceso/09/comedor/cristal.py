"""Tinta para vidrio. Se desvía el dibujo tras el objeto, sin rellenar el paño."""
import numpy as np
from scipy.ndimage import map_coordinates,distance_transform_edt

def transparentar(im,zbuf,capas,proy,ss,dist,foco,grosor,partes,tipos):
    from tinta import proyectar_caras,contornos
    h,w=im.shape
    registro=[]
    for material,p,f,t in sorted(capas,key=lambda c:-c[1][:,2].mean()):
        pts=proy(p)
        x,y=np.floor(pts[:,:2].min(0)-ss*6).astype(int).clip(0)
        u,v=np.minimum(np.ceil(pts[:,:2].max(0)+ss*6).astype(int),[w,h])
        if x>=u or y>=v:
            continue
        iz=zbuf[y:v,x:u]
        z=np.zeros_like(iz)
        a=np.zeros(iz.shape,np.int16)
        proyectar_caras(pts-[x,y,0],f,1,z,a)
        borde_solido=tipos[partes[y:v,x:u]]==3
        frente=(z>iz+1.e-6)&~borde_solido
        j,i=np.nonzero(frente)
        if not len(i):
            continue
        px=ss*foco/p[:,2].mean()
        if material=='paño':
            borde=distance_transform_edt(a)[j,i]/px
            bisel=np.exp(-((borde-9)/6.8)**2)
            dx=(2.6+5.1*bisel)*np.sign(p[:,0].mean()+1.e-9)
            dy=.8+3*bisel
        else:
            # Barriga curva y agua. Cambia más la dirección al acercarse al borde.
            izq=a.argmax(1)[j]
            der=a.shape[1]-1-a[:,::-1].argmax(1)[j]
            r=(i-(izq+der)/2)/np.maximum((der-izq)/2,1)
            factor=1 if material=='agua' else .23
            dx=-factor*r*(9+6*r*r)
            dy=factor*(1.45+1.88*r*r)
        tinta=im[y:v,x:u]
        margen=(v-y-1,u-x-1)
        fila=np.clip(j+dy*px,0,margen[0])
        col=np.clip(i+dx*px,0,margen[1])
        valido=(map_coordinates(iz,[fila,col],order=0)<z[j,i]) & (map_coordinates(a,[fila,col],order=0)>0)
        valido &= ~borde_solido[np.rint(fila).astype(int),np.rint(col).astype(int)]
        ii,jj=i[valido],j[valido]
        det=map_coordinates(tinta,[fila[valido],col[valido]],order=1)
        desplazados=np.count_nonzero((tinta[jj,ii]<99)&(det>=155))
        tinta[jj,ii]=det
        if t:
            linea=np.full_like(tinta,255)
            contornos(linea,z,a,np.array([0.,t*grosor]),np.array([0,3]),ss,4/foco,dist)
            # Conservar el contorno completo salvo donde hay otro objeto más cerca.
            from scipy.ndimage import maximum_filter
            visible=(maximum_filter(z,size=2*ss+1)>iz)&~borde_solido
            if material=='agua':
                # La elipse de nivel se entinta una sola vez.
                # Los centros de las dos tapas cierran la malla de revolución.
                filas=np.arange(a.shape[0])[:,None]
                visible&=(filas>=pts[-1,1]-y)&(filas<=pts[-2,1]-y)
                ancho=a.shape[1]
                izq=a.argmax(1)
                der=ancho-1-a[:,::-1].argmax(1)
                limite=.08*(der-izq)+ss
                columnas=np.arange(ancho)[None,:]
                visible&=((columnas<(izq+limite)[:,None])|(columnas>(der-limite)[:,None]))
            tinta[visible]=np.minimum(tinta[visible],linea[visible])
        registro.append(dict(medio=material,muestras_visibles=len(i),tinta_desviada=int(desplazados)))
    return registro
