"""Tabla con hueco pasante, cebolla y cuchillo de cocina."""
from utiles import *
VISTAS=((12,37),(-51,22),(156,58))
PAPEL=dict(grosor=1.3)
ALT=21.

def madera(o):
    a,b=[],[]
    for y,r in [(0,4),(1,1.4),(3,.2),(5,0),(16,0),(18,.3),(20,1.4),(21,4)]:
        a.append(contorno(y,anillo(380-r*2,246-r*2,23-r,16)))
        b.append(contorno(y,anillo(24+r*2,98+r*2,11+r,16)+[-157,0]))
    marco(o,a,b,2.69,[(7,1.55,Y),(0,1.4,-Y),(8,1.19,Y),(15,1.19,-Y)])
    for x,z in [(-1,-1),(1,1),(1,-1),(-1,1)]:
        p=np.array([x*183.4,0,z*116.4])
        o.trazo([p+Y*2,p+Y*19],1.39,.24,[x,0,z])
    vetas=[
       [(-187,80),(-143,77),(-98,79),(-61,83),(12,85)],
       [(-157,89),(-116,87),(-84,89)],[(34,108),(71,107),(140,102),(183,104)],
       [(115,8),(152,3),(185,3)],[(-178,-100),(-137,-96),(-62,-97),(-22,-103),(55,-108)],
       [(-183,-79),(-137,-84),(-120,-83),(-75,-85)],
       [(68,-37),(117,-35),(155,-28),(186,-26)]]
    for i,v in enumerate(vetas):
        o.gesto([(x,ALT+.1,z) for x,z in v],1.28 if i%2==0 else 1.07,.3,Y)
    for x,z,dx,dz in [(-34,3,29,38),(-30,15,26,28),(-18,5,32,39),(-41,34,58,-19),(-20,20,35,-9),(12,38,11,14)]:
        o.trazo([(x,21.1,z),(x+dx,21.1,z+dz)],1.14,.31,Y)
    for s in [-1,1]:
        o.gesto([(-164,7,s*123),(-89,8,s*123),(21,6,s*123),(104,10,s*123),(164,9,s*123)],1.19,.24,s*Z)
        o.gesto([(s*185,0,-71),(s*125,0,-67),(s*42,0,-54),(s*13,0,-53)],1.16,.21,-Y)

def cuchillo():
    o=Dibujo()
    o.material='metal'
    lomo=curva([(-145,0),(-120,9),(-75,13),(19,14),(35,14)],48)
    filo=curva([(-145,0),(-98,-18),(-52,-25),(3,-27),(32,-27),(35,-25)],58)
    perfil(o,[0,0,0],'y',np.vstack([lomo,filo[:0:-1]]),2.4,2.49,1.31)
    o.trazo(contorno(1.22,filo[3:]+[0,3.3]),1.48,.097,Y)
    o.gesto([(-111,1.3,2),(-66,1.3,6),(3,1.3,6)],1.27,.34,Y)
    o.gesto([(-67,1.3,-11),(-57,1.3,-2),(-52,1.3,4)],1.12,.38,Y)
    o.gesto([(-60,1.3,-10),(-53,1.3,-3)],1.03,.34,Y)
    perfil(o,[0,0,0],'y',[(31,14),(34,15),(46,14),(46,-10),(36,-14),(33,-13)],8,2.14,1.35)
    o.material='madera'
    t=np.arange(56)*pi/28
    u=[(44,11,3,5),(47,13,2,7),(57,13,1,8),(73,11,3,8),(108,12,1,9),
       (134,14,-2,10),(148,15,-4,10),(154,12,-4,8),(156,7,-4,5),(157,2,-4,1)]
    rings=[]
    for x,w,z,h in PchipInterpolator(np.arange(len(u)),u)(np.linspace(0,len(u)-1,90)):
        r=(abs(np.cos(t))**3.6+abs(np.sin(t))**3.6)**(-1/3.6)
        rings.append(np.c_[0*t+x,r*h*np.cos(t),z+r*w*np.sin(t)])
    o.superficie(rings,2.74,True,True)
    for j in (14,42):
        o.trazo(np.array(rings)[:,j],1.33,.08,[0,0,1 if j==14 else -1])
    o.material='metal'
    for x,z,y in [(59,1,8),(98,2,8.9),(137,-2,10)]:
        for s in (1,-1):
            tornillo(o,[x,(y-1.1)*s,z],Y*s,3.2,False)
    o.gesto([(74,8.35,-4),(100,9,-5),(115,9.3,-6),(135,10,-10)],1.17,.35,Y)
    from scipy.optimize import brentq
    a=nube(o)
    def desnivel(t):
        v=a@rot(Z,t)
        return v[a[:,0]<0,1].min()-v[a[:,0]>0,1].min()
    m=rot(Z,brentq(desnivel,0,5))@giro(8)
    return mover(o,m,[0,-(nube(o)@m)[:,1].min(),0])

def bulbo():
    o=Dibujo()
    o.material='madera'
    t=np.linspace(0,pi,98)
    def arco(z,r):
        k=1+.018*np.cos(5*t)+.012*np.sin(8*t)
        return np.c_[r*k*np.cos(t)+2*np.sin(t),r*k*np.sin(t)*.89,t*0+z]
    secc=[(-13,43),(-4,45),(9,43),(23,36),(33,24),(38,11),(43,6),(48,5)]
    a=np.array([arco(z,r) for z,r in PchipInterpolator(np.arange(len(secc)),secc)(np.linspace(0,len(secc)-1,82))])
    o.superficie(a,2.49,True,True)
    o.trazo(a[0],1.91,0,-Z)
    for r in [8,15,23,30,38]:
        o.trazo(arco(-13.11,r),1.42,.05,-Z)
    for i in [11,26,47,69,82]:
        o.trazo(a[1:70,i],1.48,.24,[np.cos(t[i]),np.sin(t[i]),0])
    for i in range(-2,3):
        o.gesto([(i*1.7,2,47),(i*2.6,3,51),(i*3.5,1,54+i%3),(i*3.8,1.3,58-i*i)],1.73,.21)
    return o

def rebanada(o,x,z,ang,r,esp=6,sube=0):
    p=Dibujo()
    a=np.linspace(0,pi,92)
    def capa(d,y):
        return np.c_[d*np.cos(a)+np.sin(a)*1.7,np.full(len(a),y),d*.9*np.sin(a)-.9*np.sin(4*a)]
    if r<36:
        def borde(y):
            return np.vstack([capa(r,y),capa(r-11,y)[::-1]])
        p.superficie([borde(0),borde(esp)],2.16,True)
        for y in [0,esp]:
            p.superficie([capa(r,y),capa(r-11,y)],2.16)
        unir(p,0,2.16)
        p.trazo(cerrado(borde(esp)),1.47,0,Y)
    else:
        p.superficie([capa(r,0),capa(r,esp)],2.16,True,True)
        p.trazo(cerrado(capa(r,esp)),1.47,0,Y)
    for d in ([r-5] if r<36 else [r-7,r-14.5,r-23]):
        p.trazo(capa(d,esp+.05),1.27,.04,Y)
    mover(p,rot(X,-sube))
    o.juntar(p,[x,ALT-nube(p)[:,1].min(),z],ang)

def modelo():
    o=Dibujo()
    madera(o)
    o.juntar(cuchillo(),[16,ALT,-58])
    o.juntar(bulbo(),[78,ALT,40],-5)
    rebanada(o,-14,-11,0,39,6,9.68)
    rebanada(o,-39,18,0,39,5,14)
    rebanada(o,-64,47,0,33,7)
    # Una capa más fina se separó al llevar los trozos al borde.
    t=np.linspace(.28,2.34,64)
    def curva_fina(r,y):
        return np.c_[r*np.cos(t)-102,0*t+ALT+y,61+r*np.sin(t)]
    o.superficie([curva_fina(23,0),curva_fina(23,4),curva_fina(26,4),curva_fina(26,0)],1.91)
    o.trazo(curva_fina(23,4),1.19,0,Y)
    for x,z,h,a,w in [(-94,-6,9,14,10),(-112,8,4,-21,14),(-92,13,5,37,10),
                      (-106,27,9,-7,13),(-118,21,7,-18,10),(-73,-6,6,25,8),(-113,-16,4,18,12)]:
        q=Dibujo()
        perfil(q,[0,h*.465,0],'y',[(-5,-2),(w*.51,-3),(w*.38,h/2),(-3,3)],h*.93,1.95,1.24)
        o.juntar(q,[x,ALT,z],a)
    return o
