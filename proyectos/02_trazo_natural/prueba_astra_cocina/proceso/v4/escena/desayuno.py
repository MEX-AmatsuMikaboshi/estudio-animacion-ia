"""La comida se monta aparte para conservar las piezas del catálogo vacías."""
from utiles import *

def huevos():
    o=Dibujo()
    t=np.linspace(0,2*pi,200,endpoint=False)
    r=(1+.056*np.sin(5*t)+.035*np.cos(9*t)+.027*np.cos(13*t+.7)+.014*np.sin(19*t))
    a=np.c_[74*r*np.cos(t),t*0,60*r*np.sin(t)+8*np.cos(t)]
    o.superficie([a,a+2*Y,a*.96+Y*3.6,a*.74+Y*4.2],2.18,True,True)
    for x,z,r in [(-33,8,23),(29,-10,21)]:
        o.torno(x,z,[(3,r*.92),(6,r),(13,r*.87),(18,r*.58),(20,r*.29),(20.6,1)],
                2.02,[],70,suave=True)
        o.gesto([(x-12,16,z-2),(x-9,18.6,z-7),(x-2,20,z-8)],1.41,.24,Y-.3*Z)
        o.trazo(aro([x,4.4,z],r+4,n=51,a=147+x,b=244+x),1.21,.34,Y)
    for i in (9,66,97,136,177):
        o.trazo(a[i:i+11]*.91+Y*4.15,1.17,.21,Y)
    return o

def cascara(k):
    p=Dibujo()
    n=67
    t=np.linspace(0,2*pi,n,endpoint=False)
    rng=np.random.default_rng(k)
    h=np.interp(np.arange(n),np.arange(0,n,3),rng.uniform(-5,4,len(t[::3])))
    def arco(r,y):
        return np.c_[r*np.cos(t),t*0+y,r*np.sin(t)]
    capas=[arco(0,0),arco(12,3),arco(18,10),arco(21,18),arco(21,25+h)]
    p.superficie(capas,2.07,True,False)
    p.trazo(cerrado(capas[-1]),1.78,0)
    m=rot(X,16 if k==1 else 37)@giro(36*k)
    return mover(p,m,[0,-(nube(p)@m)[:,1].min(),0])

def tomate(k):
    q=Dibujo()
    def lobulos(p):
        x,y,z=np.moveaxis(p,-1,0)
        a=np.arctan2(z,x)
        s=np.sin(5*a+.8*k)
        x*=(.91+.078*k)+.067*s
        z*=(.97+.031*s)
        y+=2.9*s*(y/66)**5
        return p
    q.torno(0,0,[(0,9),(2,17),(10,29),(25,37),(44,38),(57,32),(64,20),(65,12),(61,3)],2.34,
        n=92,transformar=lobulos,suave=True)
    t=np.linspace(0,1,31)
    for i in range(5):
        a=2*pi*i/5+k
        v=X*np.cos(a)+Z*np.sin(a)
        s=np.cross(v,Y)
        p=Y[None]*(64+6*np.sin(t*pi)+.5*i*t)[:,None]+(23+1.5*i)*t[:,None]*v
        w=(4.8*np.sin(pi*(t+.17)/1.17))[:,None]*s
        q.superficie([p-w,p+Y,p+w],1.64)
    q.tubo(curva([(0,63,0),(1,70,2),(6,74,4),(9,76,5)]),2.2,1.65,eje=Z)
    m=rot(X,[12,30,-21][k])@giro(91*k+18)
    return mover(q,m,[0,-(nube(q)@m)[:,1].min(),0])

def chile(k):
    o=Dibujo()
    x=np.linspace(-52,34,101)
    r=PchipInterpolator([-52,-48,-30,8,26,34],[.4,4,9,13,14,8])(x)
    z=(x/15)**2*(1 if k else -2)
    p=np.c_[x,12+np.cos(x/26)*2,z]
    o.tubo(p,r,2.19,24,Y)
    v=p[-1]
    pieza(o,v,X,[(0,9),(3,7),(6,3)],1.77)
    o.tubo(cordon([v+[4,0,0],v+[14,3,2],v+[22,7,6],v+[28,10,5]],34),2.4,1.66,eje=Y)
    o.trazo((p+r[:,None]*Y)[29:82],1.33,.32,Y)
    return mover(o,np.eye(3),[0,-nube(o)[:,1].min(),0])

def servilleta():
    o=Dibujo()
    o.material='madera'
    def tela(u,v):
        x,z=np.broadcast_arrays(np.array(u,float),np.array(v,float))
        # Comienza a caer justo antes del frente redondeado de la barra.
        s=np.maximum(0,-z-110)
        a=np.minimum(pi*.5,s/29)
        l=np.maximum(0,s-29*pi/2)
        amp=np.clip((np.abs(x)-83)/38,0,1)
        y=4+amp*(4+3*np.sin(.127*z+x/19))-l-29*(1-np.cos(a))
        k=(1-np.exp(-l/58))*np.sin(x/18)
        return np.stack([x+5*k+.036*z,y+3*k,z+s-29*np.sin(a)-4*k-4*(1-np.exp(-l/38))],-1)
    x=np.linspace(-112,115,87)
    z=np.linspace(0,1,122)[:,None]
    f=-207+.14*x+4*np.sin(.075*x)
    a=tela(x,z*(f-111)+111)
    # Doblez de cuatro mm. La cara inferior apoya en la barra.
    ang=np.minimum(np.maximum(-a[:,:,2]-110,0)/29,1)
    reverso=a.copy()
    reverso[:,:,1]-=4*np.sqrt(1-ang**2)
    reverso[:,:,2]+=4*ang
    o.superficie(a,2.33)
    o.superficie(reverso,2.33)
    for i in [0,-1]:
        o.superficie([reverso[:,i],a[:,i]],2.33)
        o.superficie([reverso[i],a[i]],2.33)
    unir(o,0,2.33)
    for i,w in [(11,1.32),(17,1.53),(33,2.07),(41,1.51)]:
        o.trazo(tela(x,f+i)-Z*.7,w,0,-Z)
    for i in [6,9,79,81]:
        o.trazo(a[:,i]+[0,.62,-.5],1.22,.04)
    for u in np.linspace(-108,110,23):
        v=-207+.14*u+4*np.sin(.075*u)
        p=tela(u,v)
        o.gesto([p,p-Y*4+X,p-Y*(11+2*np.cos(u))+X*np.sin(u)*3],1.56,.13)
    return o

def tortillas():
    o=Dibujo()
    t=np.arange(128)*pi/64
    for k in range(6):
        r=73+np.sin(5*t+.85*k)+.62*np.sin(8*t+2*k)+.64*np.cos(13*t-.8*k)
        a=np.c_[r*np.cos(t),t*0,r*.98*np.sin(t)]
        a+=[np.sin(1.7*k)*3,k*4,-k*.6]
        o.superficie([a,a+Y*3.4,a*.995+4*Y],1.64,True,True)
    for x,z,s in [(-54,-2,5),(-46,3,3),(-24,42,6),(33,24,4),(39,-39,8),(-16,-35,5)]:
        o.trazo(aro([x,24,z],(s,.59*s),n=35,a=x*2,b=x*2+295),1.12,.25,Y)
    return o

def taza():
    # La misma taza de loza del comedor, con su café.
    o=Dibujo()
    o.material='cuenco'
    o.torno(0,0,[(0,25),(5,27),(11,34),(24,40),(54,45),(73,47),(76,45),
            (75,42),(52,41),(24,36),(12,25),(11,2)],2.16,[(5,1.17),(6,1.41)],88,suave=True)
    o.tubo(curva([(43,62,0),(66,64,0),(73,51,0),(62,33,0),(38,21,0)]),5.7,1.93,eje=Z)
    o.trazo(aro([0,56,0],45.6),1.24,0)
    o.torno(0,0,[(49,38),(62,41.5)],1.48)
    return o

def mitad():
    q=Dibujo()
    def forma(p):
        x,y,z=np.moveaxis(p,-1,0)
        s=np.sin(4*np.arctan2(z,x))
        x*=1+.039*s
        z*=.92+.036*s
        return p
    q.torno(0,0,[(0,12),(4,23),(14,34),(28,39),(34,39),(35,37)],2.29,[(5,1.51)],96,forma,True)
    for i in range(3):
        a=i*120-17
        p=curva([(10,1),(18,17),(25,13),(30,1),(26,-12),(19,-16),(10,1)])
        q.trazo(contorno(35.05,p)@giro(a),1.36,.08,Y)
        for x,z in [(20,5),(22,-5)]:
            q.trazo(aro([x,35.1,z],(2,1.36),n=21)@giro(a),1.07,.19,Y)
    m=rot(X,-20)@giro(-21)
    return mover(q,m,[0,-(nube(q)@m)[:,1].min(),0])

def palita():
    # Una pala de madera adelgazada hasta la punta.
    o=Dibujo()
    perfil=[(-134,38,2),(-128,40,2.3),(-85,37,4),(-60,28,5),(-30,14,6),
            (-4,10,7),(104,13,7),(126,14,7),(136,10,5),(139,1,1)]
    a=np.arange(46)*pi/23
    r=(np.abs(np.cos(a))**3.8+np.abs(np.sin(a))**3.8)**(-1/3.8)
    p=[]
    for x,w,h in PchipInterpolator(np.arange(len(perfil)),perfil)(np.linspace(0,len(perfil)-1,123)):
        p.append(np.c_[0*a+x,h*(1+r*np.sin(a)),w*r*np.cos(a)])
    o.superficie(p,2.39,True,True)
    for k in [8,14]:
        o.trazo(np.array(p)[2:91 if k==8 else 47,k],1.38,.22,Y)
    o.trazo(aro([119,14.2,0],5),1.58,0,Y)
    return o
