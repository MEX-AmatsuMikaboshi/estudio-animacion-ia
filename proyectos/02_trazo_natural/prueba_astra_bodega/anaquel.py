"""Ángulos doblados, entrepaños y cosas apartadas para otra temporada."""
from taller import *
import carton
VISTAS=[(14,8),(-34,13),(26,34)]
PAPEL=dict(tam=(1800,2000),lado=1810)
A=522
B=217
H=1748
BALDAS=[105,553,942,1326,1714]
CARGA=[
# nivel, centro x,z, giro, dimensiones, historia
    (0,-202,-12,-2,(516,342,353),1),
    (0,275,-20,4,(345,237,296),2),
    (1,252,11,-4,(380,266,324),4),
    (2,-252,-8,3,(380,235,288),0),
    (3,197,-10,-3,(445,215,319),5)]

def estructura():
    o=Dibujo()
    o.material='metal'
    for k in (-1,1):
        for s in (-1,1):
            x,z=k*A,s*B
            ini=len(o.formas)
            o.caja((x-k*20,H/2+6,z-s*2),(40,H-12,4),1.7,2,0)
            o.caja((x-k*2,H/2+6,z-s*20),(4,H-12,40),1.7,2,0)
            unir(o,ini,2.24)
            o.trazo([(x,16,z),(x,H,z)],1.42,0,[k,0,s])
            o.caja((x-19*k,8,z-19*s),(48,16,48),3,2.23,0)
            for y in BALDAS:
                pieza(o,(x-21*k,y-17,z),Z*s,[(-2,8),(2,9),(6,8.5)],1.81,n=6)
                pieza(o,(x,y-17,z-21*s),X*k,[(-2,8),(2,9),(6,8.5)],1.77,n=6)
            # Se sugieren las correderas al cambiar de nivel.
            for j,y in enumerate([145,199,362,470,594,653,819,866,1023,1183,1243,1386,1447,1621]):
                if s<0:
                    o.trazo(aro([x-k*21,y,z-1],(5,10),'z',30),Fino(1.51,1.23 if j%3==0 else 0),0,-Z)
                o.trazo(aro([x+k,y,z-s*21],(5,10),'x',30),Fino(1.39),0,k*X)
    for y in BALDAS:
        o.caja((0,y-17,0),(2*A-9,34,2*B-9),3,2.34,1.25)
        for k in [-1,1]:
            # Escuadras de refuerzo interiores en las baldas de los extremos.
            if y in [553,1714]:
                perfil(o,[k*(A-7),y-33,0],'x',[(-213,0),(-213,-79),(-134,0)],4,1.85)
    return o

def vajilla():
    o=Dibujo()
    o.material='barro'
    o.torno(0,0,[(0,88),(8,94),(47,121),(110,131),(174,106),(184,114),(198,115),
                (200,104),(182,96),(166,98),(102,121),(51,112),(12,80)],2.13,[(1,1.38),(5,1.61),(7,1.49)],suave=True)
    for k in (-1,1):
        o.tubo(curva([[k*110,159,0],[k*148,178,0],[k*158,151,0],[k*146,122,0],[k*123,104,0]]),12.8,2.31,18,Z)
    for y,r in [(139,128),(150,124)]:
        o.trazo(aro((0,y,0),r),1.54,0)
    pieza(o,(0,200,0),Y,[(0,100),(6,111),(12,105),(28,41),(30,15),(45,21),(50,20),(53,6)],2.22,[(2,1.32),(4,1.2)])
    return o

def tazones():
    o=Dibujo()
    o.material='loza'
    for j in range(3):
        y=j*31
        o.torno(0,0,[(y,37),(y+6,39),(y+25,68),(y+56,83),(y+72,86),(y+73,81),
                (y+51,77),(y+24,57),(y+10,20)],2.06,[(1,1.24),(5,1.4)],suave=True)
    return o

def maleta():
    o=Dibujo()
    o.material='madera'
    def hundir(a):
        x,y,z=a.transpose(2,0,1).copy()
        a[...,1]-=15*np.maximum(0,y/130)**2*np.exp(-((x-37)/155)**2)*(1+.34*np.sin(z/60))
        a[...,2]+=3*np.cos(x/62)*np.sin(y/46)
        return a
    o.caja((0,124,0),(565,248,319),40,2.48,0,deformar=hundir,div=25)
    for y in (48,182):
        q=anillo(566,320,41,12,32)
        p=hundir(np.c_[q[:,0],q[:,0]*0+y-124,q[:,1]][None])[0]+124*Y
        o.trazo(cerrado(p),1.66,0)
    o.material='metal'
    for k in [-1,1]:
        # Las correas vuelven por debajo y siguen la abolladura.
        for j in (-1,1):
            q=anillo(248,319,27.2,16,42)
            p=hundir(np.c_[q[:,0]*0+169*k+j*14,q[:,0],q[:,1]][None])[0]+124*Y
            p[:,1]+=np.clip((q[:,0]-91)/33,0,1)*(4+2*np.cos(q[:,1]/70))
            p[:,2]+=2*q[:,1]/160
            o.trazo(cerrado(p),1.42,0)
    for x in (-169,169):
        o.caja((x,178,-165),(40,56,12),5,2.03,1.25)
        o.caja((x,184,-174),(22,25,7),3,1.91,0)
    for x in (-63,63):
        o.caja((x,123,-165),(28,26,16),4,1.95,0)
    p=curva([[-63,123,-170],[-60,116,-191],[-50,103,-195],[-22,100,-195],
             [31,100,-195],[56,108,-193],[63,123,-169]])
    o.tubo(p,9,2.1,14,Y)
    return o

def cuadernos():
    o=Dibujo()
    o.material='madera'
    for j,(w,h,a) in enumerate([(294,45,-4),(282,29,2),(297,38,-1),(239,26,6),(235,16,2)]):
        y=[0,45,74,112,138][j]
        q=Dibujo()
        q.caja((0,h/2,0),(w,h-3,197),3,1.91,0)
        for m in [1,h-1]:
            q.caja((0,m,-1),(w+6,2,205),1,1.71,0)
        q.caja((-w/2,h/2,0),(14,h,203),6,2.02,0)
        unir(q,0,1.85)
        q.gesto([(-w*.37,h*.4,-99),(0,h*.45,-99),(w*.4,h*.4,-99)],Fino(1.08,.89 if j in (0,2) else 0),.21,-Z)
        o.juntar(q,(-j*4,y,0),a)
    return o

def modelo():
    o=estructura()
    o.apoyos=[]
    def poner(p,n,x,z,a,etiqueta):
        lo=len(o.formas)
        o.juntar(p,(x,BALDAS[n],z),a)
        o.apoyos.append((etiqueta,n,lo,len(o.formas)))
    for n,x,z,a,tipo,i in CARGA:
        poner(carton.caja(*tipo,i),n,x,z,a,'cartón '+str(i))
    poner(vajilla(),1,-321,-6,12,'olla')
    poner(tazones(),1,-55,-92,0,'tazones')
    poner(cuadernos(),2,197,-63,7,'cuadernos')
    poner(carton.caja(317,192,254,3),3,-287,-44,2,'cartón 3')
    poner(maleta(),4,-50,1,-3,'maleta')
    return o
