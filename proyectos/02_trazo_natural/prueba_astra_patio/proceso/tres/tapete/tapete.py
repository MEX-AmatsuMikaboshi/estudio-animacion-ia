"""Fibra sobre una base de hule, con el pelo tendido en las pisadas."""
from taller import *
VISTAS=((11,34),(-55,18),(149,65))
PAPEL=dict(tam=(1820,1620),lado=1650)
def modelo():
    o=Dibujo()
    o.material='tela'
    def altura(x,z):
        return 14-3*np.exp(-((x-50)/95)**2-((z+17)/165)**2)-1.3*np.exp(-((x+127)/70)**2-(z/146)**2)
    def pelusa(p):
        x,y,z=np.moveaxis(p,-1,0)
        p[...,1]=np.where(y>0,altura(x,z)+y-5,4+y+5)-9
        m=np.exp(-((x-6)/119)**2)*np.clip((-z-174)/23,0,1)
        p[...,2]+=m*(1.3+np.sin(x*.29)*1.3)
        p[...,1]-=m*np.maximum(0,p[...,1]+4)*.18
        return p
    o.caja((0,2,0),(770,4,412),14,2.66,1.4)
    o.caja((0,9,0),(762,10,404),13,2.63,1.44,div=100,deformar=pelusa)
    def orilla(r,g):
        x,z=cerrado(anillo(762-r,404-r,12,8,46)).T
        m=np.exp(-((x-6)/119)**2)*np.clip((-z-153)/23,0,1)
        o.trazo(np.c_[x,altura(x,z)+1,z+m*(2+np.sin(x*.25)*1.4)],g,0,Y)
    orilla(36,2.3)
    orilla(67,1.74)
    for lado in [-1,1]:
        for k in range(-2,3):
            puntos=[(311*lado,68*k-27),(339*lado,68*k),(311*lado,68*k+27),(283*lado,68*k),(311*lado,68*k-27)]
            o.trazo([(x,altura(x,z)+1,z) for x,z in puntos],2.06,0,Y)
        for x in (272,266):
            o.trazo([(x*lado,15,z) for z in [-168,168]],1.72,0,Y)
    for x,z,n in [(25,-158,13),(-72,-139,4),(-89,126,5),(-8,-199,12),(-51,-199,4)]:
        for i in range(n):
            u=x+5*i+1.7*np.sin(48*i+x)
            v=z+(2 if z<-180 else 9)*np.sin(i*4.7+x)
            q=[(u,altura(u,v)+.8,v),(u+1,altura(u,v)+2,v+4),(u+2+4*np.sin(i+z),altura(u,v)+3,v+6+i%5)]
            o.gesto(q,Fino(1.4),.24,Y)
    return o
