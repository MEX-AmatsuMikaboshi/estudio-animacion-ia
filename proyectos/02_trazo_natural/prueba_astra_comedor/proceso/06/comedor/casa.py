"""Ventana al patio y detalles de la familia."""
from taller import *
def maceta():
    o=Dibujo()
    o.material="barro"
    o.torno(0,0,[(0,63),(9,65),(107,86),(113,94),(136,94),(141,89),(141,79),(121,76)],
            2.66,[(1,1.55),(3,1.78),(6,1.38)])
    o.trazo(aro((0,89,0),83),1.45,0)
    o.material="hoja"
    # Hojas carnosas, unas erguidas y las más viejas caídas hacia la ventana.
    ramas=[(-90,356,20,61),(-185,196,2,85),(71,323,25,42),(157,177,40,83),
           (-95,89,-102,123),(-22,245,-75,72),(138,92,-98,133),(38,155,-113,101),(109,237,-44,84)]
    for i,(x,y,z,h) in enumerate(ramas):
        t=np.linspace(0,1,75)[:,None]
        v=np.array([z,0.,-x])
        v/=np.linalg.norm(v)
        a=np.array([x,0,z])*(.08+.92*t**1.35)+(122+np.sin(pi*t)*h+t*(y-122))*[0,1,0]
        ancho=(23+4*(i%3))*np.sin(t**1.22*pi)**.86
        ancho2=ancho*([0,.61,0]+v)
        o.superficie([a-ancho2,a+ancho*[0,.26,-.35],a+ancho2],2.14)
        if i in (2,4,6,7):
            o.trazo((a+ancho*[0,.30,-.37])[14:56],1.27,.36)
    return o



def cortina(s):
    q=Dibujo()
    q.material='tela'
    f,t=np.meshgrid(np.linspace(0,1,156),np.linspace(0,1,107))
    def tela(f,t):
        # Un lado recogido, el otro apenas sujeto con una cinta.
        h=.62+.055*s
        pl=(t-h)/h
        ancho=(136+291*pl**2+np.maximum(t-h,0)*370)*(1+.06*s)
        u=f*(6.5+.42*s)*pi+.37*np.sin(9*f+s)+.34*t
        x=s*(610+82*f-ancho*(1-f)+53*np.sin(t*pi)+12*np.sin(t*8+2*f+s))
        y=2170-t*(954+22*s+32*f+26*np.sin(f*8+s)*t+9*np.cos(u)*t)
        z=-142-50*np.sin(t*pi)+(39-23*np.exp(-(pl/.22)**2))*np.sin(u)
        return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
    q.superficie(tela(f,t),2.38)
    q.trazo(tela(f[0],.97),1.22,0)
    h=.62+.055*s
    for u,com,fin in [(.12,.01,h-.1),(.36,.14,h-.054),(.74,.025,h-.12),
                      (.24,h+.051,.84),(.68,h+.058,.95),(.88,h+.068,.89)]:
        q.trazo(tela(u,np.linspace(com,fin,65))-[0,0,2],1.39,.28)
    # Cinta y dos cabos.
    a=np.linspace(0,1,56)
    b=tela(a,h)
    b[:,2]=-218-15*np.sin(pi*a)
    b[:,1]+=23*a-16*np.sin(pi*a)
    q.superficie([b-21*Y,b+21*Y],2.23)
    c=b[26]
    for d in [-1,1]:
        m=c+(a*a)[:,None]*[39*d,-133-30*d,21]+np.sin(a[:,None]*pi)*[16*d,-27,-53]
        q.superficie([m+16*X,m-16*X],2.)
    q.caja(c-[0,0,13],(48,54,39),17,2.19,0)
    return q

def ventana():
    q=Dibujo()
    q.material='metal'
    for s in [-1,1]:
        q.caja((s*631,1570,0),(38,978,78),4,2.07,1.17)
        q.caja((0,1570+s*470,0),(1244,38,78),4,2.07,1.25)
        for i in [-1,1]:
            q.caja((s*304+304*i,1570,19*s),(29,906,34),3,2,0)
            q.caja((s*304,1570+433*i,19*s),(601,33,34),4,1.88,0)
    q.caja((0,1512,-54),(29,115,38),6,1.97,0)
    q.caja((0,1058,-81),(1426,46,260),6,2.21,1.21)
    tubo(q,(-816,2170,-145),(816,2170,-145),14,2.31)
    for s in [-1,1]:
        pieza(q,[s*816,2170,-145],X*s,[(0,23),(16,28),(39,22),(47,4)],2.27)
        tubo(q,(s*772,2170,0),(s*772,2170,-145),10,2.0)
        q.juntar(cortina(s))
    p=maceta()
    mover(p,np.eye(3)*.86)
    q.juntar(p,(147,1081,-114),31)
    return q

def lampara():
    q=Dibujo()
    q.material='metal'
    q.torno(0,0,[(209,6),(1320,6)],2.03)
    q.torno(0,0,[(182,63),(202,59),(218,38),(234,30),(252,30),(254,13)],2.14,[(2,1.31)],88,suave=True)
    q.torno(0,0,[(-11,4),(0,37),(27,60),(70,53),(99,33),(187,28)],1.94,[],70,suave=True)
    q.material='cuenco'
    q.torno(0,0,[(186,65),(161,117),(108,173),(52,213),(27,240),(15,239),
                (12,232),(22,222),(50,201),(109,161),(163,98),(177,64)],
            2.27,[(4,1.48),(6,1.19)],136,suave=True)
    q.trazo(aro([0,47,0],219,n=150),1.16,0)
    for i in range(22):
        t=i*pi/11
        p=np.linspace(0,1,17)
        v=[]
        for a,b,y,z in [(-.084,0,83,105),(0,.084,105,83),(.084,0,83,61),(0,-.084,61,83)]:
            ang=t+a+(b-a)*p
            h=y+(z-y)*p
            r=np.interp(h,[52,79,108],[213,196,173])+1.65
            v.append(np.c_[r*np.cos(ang),h,r*np.sin(ang)])
        q.trazo(np.vstack(v),1.32,0,[np.cos(t),.45,np.sin(t)])
    return q

def reloj():
    q=Dibujo()
    pieza(q,[0,0,-4],-Z,[(0,169),(23,185),(47,183),(60,175),(60,165),(53,158)],2.42,[(3,1.32),(5,1.42)],131)
    for k in range(12):
        a=k*pi/6
        v=np.cos(a)*X+np.sin(a)*Y
        r=114 if k%3==0 else 131
        q.trazo([r*v-60*Z,145*v-60*Z],3.16 if k%3==0 else 2.23,0,-Z)
    for v in ([72,47,-64],[-50,111,-64]):
        tubo(q,(0,0,-64),v,5,1.94)
    pieza(q,[0,0,-65],-Z,[(0,12),(9,11)],2.09)
    return q

def dibujo():
    # Una casita y dos cerros, encerrados en un marco de madera sencillo.
    q=Dibujo()
    q.caja((0,0,-19),(523,414,38),5,2.14,1.22)
    q.caja((0,0,-39),(465,356,7),3,1.64,0)
    def raya(p,w=1.65):
        q.trazo([(x,y,-44) for x,y in p],w,.035)
    raya([(-201,-39),(-96,70),(-21,-2),(91,101),(199,-34)])
    raya([(-202,-115),(-114,-102),(-64,-112),(152,-94),(196,-107)])
    raya([(-99,-103),(-99,-31),(-48,12),(2,-34),(2,-106)])
    raya([(-115,-45),(-47,20),(22,-51)])
    raya([(-72,-110),(-72,-60),(-45,-60),(-45,-111)])
    raya([(83,-101),(83,-34),(123,-33),(123,-96)])
    q.trazo(aro([-20,89,-45],27,'z'),1.67,0)
    for k in range(7):
        d=np.cos(.897*k)*X+np.sin(.897*k)*Y
        q.trazo([[-20,89,-44]+r*d for r in [37,52]],1.36,.17)
    q.gesto([(x,y,-46) for x,y in [(81,-43),(46,-7),(70,17),(95,43),(117,23),(157,-10),(128,-39),(81,-43)]],1.68,.02)
    return q
