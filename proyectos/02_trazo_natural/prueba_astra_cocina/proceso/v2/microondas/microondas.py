"""Horno de sobremesa. Bisagra a la izquierda y plato sobre rodillos."""
from utiles import *
VISTAS=((24,14),(-28,14),(143,35))
PAPEL=dict(grosor=1.24)
ANGULO=58.
EJE=[-213,0,-154]

def recta(c,w,h,r):
    x,y,z=c
    p=anillo(w,h,r,17)
    return np.c_[x+p[:,0],y+p[:,1],z+0*p[:,0]]

def caja(o):
    for x in (-186,186):
        for z in (-109,109):
            o.torno(x,z,[(0,16),(4,17),(13,17),(16,21)],2.5,[(1,1.27)])
            tornillo(o,[x,1.8,z],-Y)
    o.material='metal'
    exterior=[recta([0,145,z],452-2*d,262-2*d,13-d)
              for z,d in [(-146,5),(-145,2),(-141,0),(132,0),(136,4)]]
    interior=[recta([-46,140,z],306+2*d,184+2*d,17+d)
              for z,d in [(-146,5),(-144,2),(-140,0),(118,0),(126,-6)]]
    marco(o,exterior,interior,2.73,[(0,1.94,-Z),(4,1.33,Z),(5,1.47,-Z),(9,1.92,-Z)])
    for i in (8,26,44,62):
        p=exterior[2][i]
        o.trazo([p,exterior[3][i]],1.54,.08,p-[0,145,p[2]])
        p=interior[2][i]
        o.trazo([p,interior[3][i]],1.32,.12,[-46,140,p[2]]-p)
    o.caja([0,145,135],[435,243,18],7,2.54,1.34,vertical=False)
    o.trazo(cerrado(recta([-46,140,125.8],292,170,12)),1.46,0,-Z)
    o.trazo(cerrado(recta([-45,141,-146.4],339,222,19)),1.48,0,-Z)
    for y in (79,193):
        o.trazo(cerrado(recta([118,y,-146.45],8,19,3)),1.5,0,-Z)
    # Espalda, ventilación agrupada y tapitas de los tornillos.
    o.caja([-55,142,151],[296,197,24],12,2.16,1.48)
    for x in [-205,205]:
        for y in [37,251]:
            tornillo(o,[x,y,143],Z,4.6)
    for i in range(8):
        for x in (135,174):
            o.trazo([[x-14,138+i*9,144],[x+14,138+i*9,144]],2.06,.14,Z)
        o.trazo([[226,158+i*9,21],[226,158+i*9,98]],2.1,.1,X)
    for x in (-145,-82):
        for i in range(6):
            o.trazo([[x-25,102+8*i,163],[x+25,102+8*i,163]],1.74,.08,Z)
    for x in (-106,92):
        for i in range(5):
            o.trazo([[x-52,14,-12+i*11],[x+15,14,-12+i*11]],1.91,.06,-Y)
    for i in range(5):
        o.trazo([[-144+i*14,276,48],[-144+i*14,276,92]],1.41,.13,Y)
    for i in range(5):
        o.trazo([[-199,157+i*7,-64],[-199,157+i*7,3]],1.68,.1,X)
    o.material='madera'
    o.caja([175,145,-156],[97,255,24],9,2.44,1.43)
    for y,ang in [(201,63),(94,125)]:
        dial(o,[175,y,-168],25,ang)
    o.trazo([[140,148,-168],[210,148,-168]],1.24,.14,-Z)

def plato(o):
    o.material='metal'
    o.torno(-46,-10,[(48,20),(57,20),(60,32)],1.8)
    banda(o,[-46,53,-10],'y',80,2.6,1.57)
    for a in np.radians([60,180,300]):
        d=[np.cos(a),0,np.sin(a)]
        pieza(o,[-46,53,-10]+np.array(d)*80,d,[(-5,5),(5,5)],1.6,[(0,1.1)])
    o.material='vidrio'
    o.torno(-46,-10,[(58,85),(58,105),(60,111),(65,116),(68,116),(69,113),(65,107),(63,99)],
            2.75,[(4,1.61),(7,1.39)],184,suave=True)
    o.trazo(aro([-46,63,-10],82,n=82,a=166,b=310),1.29,.25,Y)

def puerta():
    p=Dibujo()
    a=[recta([167,145,z],341-2*d,252-2*d,11-d)
       for z,d in [(-29,6),(-28,3),(-24,0),(-3,0),(1,4)]]
    b=[recta([149,143,z],242+2*d,157+2*d,18+d)
       for z,d in [(-29,7),(-23,1),(-9,0),(1,4)]]
    marco(p,a,b,2.79,[(0,1.72,-Z),(4,1.45,Z),(5,1.52,Z),(8,1.83,-Z)])
    p.trazo(cerrado(recta([164,145,1],320,228,18)),1.67,0,Z)
    for x,y in [(88,124),(211,152)]:
        p.trazo([[x-20,y-29,-15],[x+20,y+29,-15]],1.61,.34)
        p.trazo([[x-4,y-24,-15],[x+18,y+8,-15]],1.27,.38)
    for y in (79,193):
        perfil(p,[331,y,0],'z',[(-5,-7),(5,-7),(5,7),(-5,7)],7,1.8,0)
        perfil(p,[331,y,0],'x',[(1,7),(18,7),(22,-5),(17,-9),(13,-4),(1,-4)],8,2.2,1.25)
    t=cordon([(302,50,-23),(302,51,-51),(302,62,-66),(302,98,-72),(302,190,-72),
              (302,227,-66),(302,237,-51),(302,238,-23)],166)
    p.tubo(t,10+2*np.cos(np.linspace(0,pi,len(t))*2),2.68,28,X)
    for i in (0,-1):
        pieza(p,t[i]-Z*4,-Z,[(-2,15),(6,15),(10,13)],2.08,[(1,1.4)])
    p.trazo(t[27:-27]-Z*10.5,1.31,.24,-Z)
    return p

def modelo():
    o=Dibujo()
    caja(o)
    plato(o)
    for y in (27,234):
        pieza(o,[-213,y,-154],Y,[(0,10),(30,10)],2.14,[(1,1.17)])
    o.juntar(puerta(),EJE,ANGULO)
    return o
