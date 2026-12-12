"""Costilla de Adán (Monstera deliciosa) en maceta de barro. mm, Y arriba.

La ventana queda hacia -Z (y un poco a -X): casi todas las hojas se voltean hacia allá.
Una hoja alta va amarrada al tutor porque ya se vencía hacia la luz.
"""
from tinta import Dibujo, curva, aro, malla, np, pi
from blandos import gauss

TIERRA=318

def maceta(o):
    # Barro: cuerpo que se abre, labio grueso y plato abajo.
    perfil=[(10,116),(16,123),(276,158),(281,165),(286,171),(330,173),(336,169),(337,160),(331,152),(300,148)]
    o.torno(0,0,perfil,2.6,[(3,1.5)],n=96)
    o.torno(0,0,[(0,150),(3,162),(26,187),(30,191),(32,186),(14,170),(12,0)],2.4,n=96)
    o.torno(0,0,[(TIERRA-8,148),(TIERRA-2,120),(TIERRA,0)],2.0,n=96)
    # Tallo grueso del que salen las hojas.
    o.tubo(curva([(0,TIERRA-30,0),(6,TIERRA+60,-8),(14,TIERRA+130,-20)],20),
           np.linspace(26,20,20),2.4,16,eje=(1,0,0))

def tutor(o):
    # Palo de bambú con sus nudos.
    p0=np.array([38,TIERRA-40,-18.])
    p1=np.array([58,1130,-52.])
    o.tubo(np.linspace(p0,p1,30),np.linspace(10,8.5,30),2.3,14,eje=(1,0,0))
    d=(p1-p0)/np.linalg.norm(p1-p0)
    for t in (.33,.66):
        c=p0+(p1-p0)*t
        u=np.cross(d,[1,0,0])
        u/=np.linalg.norm(u)
        v=np.cross(d,u)
        a=np.linspace(0,2*pi,50)
        r=10.6-1.5*t
        o.trazo(c+r*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v),1.3,0)
    return p0,p1

def contorno(th,L,lobulo=.24):
    # Corazón: punta en th=0, el seno donde entra el tallo en th=pi.
    r=((1+np.cos(th))/2)**.78+lobulo*np.exp(-((np.abs(th)-2.55)/.42)**2)
    return L*r*(1-.06*np.cos(2*th))

def hoja(o,P,phi,alfa,L,cortes,cae=.1,giro=0.,peso=1.7):
    """Lámina con su vena central. P: donde entra el tallo. phi: rumbo; alfa: cuánto baja la punta."""
    phi,alfa,giro=np.radians(phi),np.radians(alfa),np.radians(giro)
    X=np.array([np.cos(alfa)*np.sin(phi),-np.sin(alfa),np.cos(alfa)*np.cos(phi)])
    Y=np.array([np.cos(phi),0,-np.sin(phi)])
    N=np.cross(X,Y)
    if N[1]<0:
        N=-N
    Y,N=np.cos(giro)*Y+np.sin(giro)*N,-np.sin(giro)*Y+np.cos(giro)*N
    def mundo(x,y,h):
        return P+x[...,None]*X+y[...,None]*Y+h[...,None]*N
    def lamina(s,f,lado):
        # s: a lo largo de la vena (0 tallo, 1 punta). f: de la vena (0) a la orilla (1).
        # Corazón: el ancho nace en cero en el tallo y los lóbulos de la base se van
        # hacia atrás, así la orilla da la vuelta redonda hasta el seno.
        hw=.56*L*np.sin(pi*s)**.5*(1-.25*s)
        x=L*(s-.24*f**1.3*(1-s)**6)
        y=lado*f*hw
        h=-cae*L*f**2*(hw/(.5*L))**2-.09*L*np.clip(x/L,0,None)**2.2+.025*L*np.sin(x/L*4+lado)*f
        return mundo(x,y,h)
    nf=26
    f=np.linspace(0,1,nf)
    V=[]
    F=[]
    n=len(cortes)
    for lado in (-1,1):
        # Cada corte sigue una vena lateral: nace en la vena central y sale hacia la punta.
        bordes=[]
        for k in range(n):
            # (Revisión final: cortes parejos a los dos lados de la vena se leían como
            # pluma. Ahora cada corte tiene su largo y su lugar. Probé también agujeros que
            # no llegan a la orilla, pero en almendra y con algo visto a través parecían ojos:
            # se quitaron.)
            semilla=k*2+(lado>0)+int(L)
            azar=(np.sin(semilla*12.9898)*43758.5453)%1
            sk=.2+.6*(k+.5+.18*lado)/n+.05*(azar-.5)
            f0=.3+.24*azar
            c=sk+.2*np.clip(f-f0,0,None)
            # Encargo 36: el corte se abre hacia la orilla (entre dos gajos se ve aire)
            # y empieza redondo, no en punta de ancho cero: así no se junta la tinta.
            wmax=.03+.008*np.sin(k*1.3+lado)
            w=wmax*np.clip((f-f0)/(1-f0),0,1)**.5
            bordes.append((c,w))
        cols=[np.zeros(nf)]
        es_corte=[]
        for c,w in bordes:
            cols+= [c-w,c+w]
            es_corte+=[False,True]
        cols.append(np.ones(nf))
        es_corte.append(False)
        filas=[]
        seg=[]
        for a,b,corte in zip(cols[:-1],cols[1:],es_corte):
            m=1 if corte else max(3,int(np.ceil(np.mean(b-a)/.02)))
            for k in range(m):
                filas.append(a+(b-a)*k/m)
                seg.append(corte)
        filas.append(cols[-1])
        S=np.array(filas).T
        nt=S.shape[1]
        Fm=np.repeat(f[:,None],nt,1)
        q=lamina(S,Fm,lado).reshape(-1,3)
        caras=malla(nf,nt,False)
        jmin=(caras%nt).min(1)
        caras=caras[~np.array(seg)[jmin]]
        F.append(caras+sum(len(v) for v in V))
        V.append(q)
    # Las dos mitades son una sola pieza: la vena no se dibuja como borde.
    o.superficie_caras(np.vstack(V),np.vstack(F),peso)
    # Vena central por las dos caras (la que no se ve la tapa la propia hoja).
    # Encargo 36: vena más fina y que no llega a la punta (lo secundario no pesa).
    s=np.linspace(.04,.82,50)
    for lado in (1,-1):
        p=lamina(s,s*0,1)+lado*3.5*N
        o.trazo(p,.95,(.1,.6))
    return X,Y,N

def tallo(o,B,P,X,N,peso=2.2,r0=7.5,r1=4.):
    # Sale casi derecho de la tierra, se abre en arco y entra a la hoja por debajo:
    # la punta del tallo queda tapada por la lámina.
    B,P=np.asarray(B,float),np.asarray(P,float)
    alto=P[1]-B[1]
    fuera=(P-B)*[1,0,1]
    fin=P-N*15+X*3
    camino=curva([B,B+[0,.32*alto,0]+fuera*.15,B+[0,.8*alto,0]+fuera*.55,
                  fin-X*55+[0,18,0]-N*10,fin],60)
    o.tubo(camino,np.linspace(r0,r1,60),peso,12,eje=(1,0,0))
    return camino

# Rumbo (grados, 180 = hacia -Z), altura del nacimiento de la hoja, alcance, cuánto
# baja la punta, largo, cortes (ángulo de la vena y desde qué parte del radio),
# cuánto cuelgan las mitades y giro sobre la vena. Casi todas miran a la ventana.
# Encargo 36: sólo dos o tres cortes por lado (cuentan los elementos de la lista) y
# no todas miran a la ventana: la planta se voltea al regarla y unas hojas quedaron
# hacia el cuarto. Rumbo local = rumbo en el cuarto + 18 (la maceta va girada -18).
HOJAS=[(166,860,250,50,440,[0,0,0],.07,4),
       (158,650,330,52,410,[0,0,0],.08,-8),
       # (Revisión final: estas dos se ven de canto desde la cámara 2 y sus cortes hacían
       # dientes de pluma. Una es hoja joven, entera; la otra tiene un solo corte.)
       (196,720,300,48,385,[],.07,10),
       (168,430,390,60,365,[0],.09,-4),
       (128,560,280,50,330,[0,0],.07,12),
       (103,600,250,46,330,[0,0],.07,-10),
       (218,1000,150,58,200,[],.04,14),
       (48,620,210,56,300,[0,0],.08,6)]

def planta(v=3):
    o=Dibujo()
    maceta(o)
    p0,p1=tutor(o)
    for i,(phi,alto,alcance,alfa,L,cortes,cae,giro) in enumerate(HOJAS):
        if v<2 and i in (6,7):
            continue
        a=np.radians(phi)
        dirh=np.array([np.sin(a),0,np.cos(a)])
        # Cada tallo nace del tallo grueso a otra altura.
        B=np.array([8+(i%3)*3,TIERRA+30+(i*37)%110,-10-(i%2)*8])+dirh*15
        P=np.array([0,TIERRA+alto,0])+dirh*alcance
        X,Y,N=hoja(o,P,phi,alfa,L,cortes if v>1 or i<4 else cortes[:2],cae,giro)
        cam=tallo(o,B,P,X,N)
        if i==0 and v>1:
            # Amarre de cordón: una vuelta al tutor y otra al tallo, con el nudo y dos puntas.
            k=np.argmin(np.abs(cam[:,1]-760))
            q=cam[k]
            t=p0+(p1-p0)*((760-p0[1])/(p1[1]-p0[1]))
            m=(q+t)/2
            d=(q-t)
            d/=np.linalg.norm(d)
            e=np.cross(d,[0,1,0])
            e/=np.linalg.norm(e)
            lazo=[t-d*12+e*0,t+e*12,m+e*9,q+e*9,q+d*9,q-e*9,m-e*9,t-e*12,t-d*12]
            o.tubo(curva(lazo,70),1.8,1.5,8,eje=(0,1,0))
            o.tubo(curva([m-e*9,m-e*14+[0,-25,0],m-e*10+[0,-55,4]],20),1.6,1.4,8,eje=(1,0,0))
            o.tubo(curva([m-e*8,m-e*2+[0,-30,6],m+[6,-48,10]],20),1.6,1.4,8,eje=(1,0,0))
    return o
