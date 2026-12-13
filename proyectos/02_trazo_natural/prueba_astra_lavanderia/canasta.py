"""Canasta calada con un montón de ropa y una manga sobre el frente."""
from oficio import Dibujo,cerrado,np,pi,curva,unir,oval
from scipy.interpolate import CubicSpline,PchipInterpolator
from tendedero import vector,b,lapiz
VISTAS=[(16,11),(-49,22),(31,47)]
def perimetro():
    q=cerrado(oval(0,538,-176,176,3.66,n=560))[:,[0,2]]
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    return CubicSpline(s/s[-1],q,bc_type='periodic')
plano=perimetro()

def pared(u,y,d=0):
    u,y=np.broadcast_arrays(u,y)
    a=plano(u)
    x,z=a[...,0],a[...,1]
    f=1-.19*((224-y)/224)
    return vector(x*(f+d/269),y,z*(f+d/176))

def plastico(o):
    o.material='madera'
    # Borde de cada celda y óvalo concéntrico. La costura entre celdas no se imprime.
    t=np.arange(64)*pi/32
    c,s=np.cos(t),np.sin(t)
    r=np.maximum(abs(c),abs(s))
    q,p=c/r,s/r
    for fila,(bajo,alto) in enumerate([(14,100),(100,178),(178,229)]):
        for j in range(20):
            u=j/20
            h=(alto+bajo)/2
            du=.025
            dy=(alto-bajo)*.5
            asa=fila==2 and j%10==0
            if fila==2 and j%10 in (1,9):
                continue
            if asa:
                du*=3
            marco=[pared(u+q*du,h+p*dy,d) for d in (0,-4)]
            if fila<2 or asa:
                m=3.5 if asa else 2.25
                rr=(abs(c)**m+abs(s)**m)**(-1/m)
                x=u+du*(.682 if asa else .45)*rr*c
                y=h+dy*(.727 if asa else .575)*rr*s
                a,z=[pared(x,y,d) for d in (0,-4)]
                o.superficie([marco[0],a,z,marco[1]],2,True)
                o.trazo(cerrado(a),1.78 if asa else 1.53,0)
                o.trazo(cerrado(z),1.37,0)
            else:
                for i,g in enumerate(marco):
                    o.superficie([g,np.broadcast_to(pared(u,h,-4*i),g.shape)],2,True)
    u=np.arange(640)/640
    inf=[pared(u,h,d) for h,d in [(14,0),(8,-2),(2,-8),(0,-16),(10,-19),(14,-4)]]
    o.superficie(inf,2.55,True)
    o.superficie([inf[4],inf[4]*[0,1,0]],2.45,True)
    o.trazo(cerrado(inf[1]),1.52,0)
    unir(o,0,2.43)
    secc=[(228,-4),(239,-6),(245,-3),(247,7),(246,13),(241,17),(225,19),(220,14),(223,9),(228,0)]
    a=np.array([pared(u,y,d) for y,d in secc])
    o.superficie(a,2.77,True)
    o.trazo(cerrado(a[2]),1.77,0)
    o.trazo(cerrado(a[5]),1.58,0)
    for k in (0,.5):
        m=np.linspace(k-.059,k+.059,68)
        perfil=np.array([pared(m,y,d) for y,d in [(226,-4),(247,-7),(251,2),(250,12),(243,19),(224,21),(218,15),(219,6),(226,-4)]])
        o.superficie(perfil.swapaxes(0,1),2.52,True,True)

def camisa(u,t):
    # Doblar sobre el borde cargando a la izquierda. La punta que cuelga se tuerce.
    j=u+.042*np.sin(6*t)-.012*t
    d=16*b(j,.22,.107)-12*b(j,.395,.06)+8*b(j,.496,.19)+20*b(j,.789,.083)
    x=-155+160*u+23*t+13*t*t-24*t*t-16*t**3+12*np.sin(4*t+u)
    z=PchipInterpolator([0,.2,.39,.54,.65,.82,1],[6,-50,-139,-202,-211,-205,-196])(t)
    y=PchipInterpolator([0,.2,.39,.54,.65,.82,1],[224,312,286,267,229,157,111])(t)
    y=y-51*b(t,0,.124)-95*b(u,1,.18)*b(t,.134,.127)-71*b(u,0,.195)*b(t,.14,.117)+d*np.clip(3-5*t,0,1)+20*(1-u)*t**3-5*b(u,.87,.18)*t**6+7*b(u,.25,.1)*t**5+6*t**18*(b(u,0,.025)+b(u,1,.024))
    z=z-d*np.clip(5*t-1,0,1)+21*b(u,.584,.219)*t**2
    return vector(x,y,z)

def ropa(o):
    o.material="tela"
    u=np.linspace(0,1,159)
    v=np.linspace(0,1,107)[:,None]
    # Paño que llena la base.
    def base(x,z):
        x,z=np.broadcast_arrays(x,z)
        y=212+16*np.sin(x/62-z/85)+10*np.cos((x+z)/31)+17*np.cos(z/24)-28*(x/222)**4
        return vector(x,y,z)
    a=base(209*(2*u-1),116*(2*v-1))
    a[...,0]*=1-.188*(a[...,2]/116)**6
    o.superficie(a,2.52)
    for p in [a[0],a[-1],a[:,0],a[:,-1]]:
        o.superficie([p,p*[.83,0,.81]+[0,11,0]],2.35)
    # Dos piezas que se amontonan detrás de la que se sale.
    def vuelta(x,z):
        j=x+.089*np.sin(4*z)
        a=z*pi
        return vector(9+186*x-32*z-18*b(z,0,.17)*x,198+np.sin(a)**.73*(157-37*x)+10*np.sin(10*j)-99*b(x,1,.144)-73*b(x,0,.099),
               -106+213*z+15*np.cos(4*x)+12*np.sin(a*2+3*x))
    o.superficie(vuelta(u,v),2.84)
    r=lapiz(o,vuelta)
    r([(.1,.08),(.22,.25),(.36,.36),(.571,.45)],1.95,.33)
    r([(.84,.22),(.673,.35),(.655,.51)],2.09,.42)
    r([(.89,.368),(.784,.498),(.782,.575)],1.82,.33)
    r([(.089,.18),(.089,.88)],1.73,.06)
    r([(.195,.168),(.281,.231),(.362,.287)],1.56,.35)
    def arruga(x,z):
        a=x-.21*np.sin(3*z)
        y=194+96*np.sin(pi*z)**.62+47*np.sin(pi*x)**.65-18*b(a,.21,.105)-29*b(a,.62,.118)+13*np.cos(x*6)-37*b(x,0,.125)-26*b(x,1,.146)
        return vector(-197+261*x+16*z,y,-23+147*z-27*np.sin(pi*x)*np.sin(z*4))
    o.superficie(arruga(u,v),2.97)
    r=lapiz(o,arruga)
    r([(.16,.07),(.213,.27),(.32,.41),(.365,.67)],2.11,.24)
    r([(.838,.04),(.761,.301),(.76,.523)],1.95,.41)
    r([(.763,.161),(.684,.281),(.607,.364)],1.71,.38)
    o.superficie(camisa(u,v),2.98)
    r=lapiz(o,camisa)
    for t in [.864,.906,.974]:
        r([(0,t),(1,t)],1.6,.017)
    for x in [.035,.967]:
        r([(x,.24),(x,.99)],1.54,.08)
    for p in [[(.093,.226),(.177,.32),(.26,.422),(.352,.528)],
              [(.346,.219),(.463,.269),(.553,.331)],
              [(.479,.439),(.419,.546),(.37,.751),(.331,.896)],
              [(.817,.341),(.695,.523),(.654,.639),(.668,.788)],
              [(.914,.962),(.782,.854),(.765,.754)]]:
        r(p,2.08,.28)

def modelo():
    o=Dibujo()
    plastico(o)
    ropa(o)
    return o
