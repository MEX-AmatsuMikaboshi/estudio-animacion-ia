"""Fibra sobre una base de hule, con el pelo tendido en las pisadas."""
from taller import *
VISTAS=((7,28),(-55,18),(149,65))
PAPEL=dict(tam=(1820,1620),lado=1650)
def modelo():
    o=Dibujo()
    o.material='tela'
    def altura(x,z):
        return 14-3*np.exp(-((x-50)/95)**2-((z+17)/165)**2)-1.3*np.exp(-((x+127)/70)**2-(z/146)**2)
    def pelusa(p):
        x,y,z=np.moveaxis(p,-1,0)
        p[...,1]=np.where(y>0,altura(x,z)+y-5,4+y+5)-9
        return p
    o.caja((0,2,0),(770,412/103,412),14,2.66,1.4)
    o.caja((0,9,0),(762,10,404),13,2.63,1.44,div=58,deformar=pelusa)
    def orilla(r,g):
        x,z=cerrado(anillo(762-r,404-r,12,8,46)).T
        o.trazo(np.c_[x,altura(x,z)+1,z],g,0,Y)
    orilla(36,2.3)
    orilla(67,1.74)
    for lado in [-1,1]:
        for k in range(-2,3):
            puntos=[(311*lado,68*k-27),(339*lado,68*k),(311*lado,68*k+27),(283*lado,68*k),(311*lado,68*k-27)]
            o.trazo([(x,altura(x,z)+1,z) for x,z in puntos],2.06,0,Y)
        for x in (272,266):
            o.trazo([(x*lado,15,z) for z in [-168,168]],1.72,0,Y)
    for x,z,n in [(60,-135,9),(-122,-51,7),(162,14,5),(-84,90,6),(-243,-149,3),(226,138,5)]:
        for i in range(n):
            u=x+7*i
            v=z+5*np.sin(i*4.7)
            q=[(u,altura(u,v)+.8,v),(u+1,altura(u,v)+2,v+4),(u+4,altura(u,v)+3,v+8+i%4)]
            o.gesto(q,Fino(1.4),.24,Y)
    return o
