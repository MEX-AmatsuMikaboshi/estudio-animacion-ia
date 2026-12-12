"""Sofá de tres plazas con cojines sueltos. mm, Y arriba, frente hacia -Z, centro en x=0.

El asiento izquierdo es el de todas las noches: hundido, con su respaldo caído
y un cojín aplastado contra el brazo. Sobre el brazo derecho, una cobija doblada.
"""
from tinta import Dibujo, curva, aro, np, pi, giro
from blandos import Cojin, Suelto, base, gauss

ASIENTO=330      # altura de la base bajo los cojines
XS=(-553,0,553)  # centros de los tres lugares

def patas(o):
    for sx in (-1,1):
        for sz in (-1,1):
            # Pata torneada que se afina hacia el piso; nace bajo el brazo.
            o.torno(sx*972,sz*392,[(0,15.5),(4,16.5),(60,20),(104,23.5),(112,24.5),(118,27)],2.55,
                    [(1,1.2)])

def armazon(o,v):
    # Base que recibe los cojines del asiento.
    o.caja((0,220,-58),(1664,220,772),26,2.55,0,bisel=22)
    # Brazos de caja con un panel cosido al frente.
    for s in (-1,1):
        def brazo(p,s=s):
            # El brazo se abomba un poco hacia afuera a media altura.
            f=np.clip((p[...,1]+270)/540,0,1)
            p[...,0]+=s*6*np.sin(pi*f)*(np.sign(p[...,0])*s>0)
            return p
        o.caja((s*925,380,0),(190,540,902),34,2.7,1.5,deformar=brazo,div=6,bisel=30,vertical=False)
        panel=Cojin(132,468,3,base((0,0,-1)),(s*925,372,-451+1),corona=4,panza=0,n=9)
        a=np.sin(np.linspace(-pi/2,pi/2,41))
        u,t=np.meshgrid(a,a)
        q=panel.cara(u,t)
        o.superficie(q,2.0)
    # Respaldo fijo detrás de los cojines.
    o.caja((0,452,386),(1664,684,128),30,2.6,1.45,bisel=44,vertical=False)

def asientos(o,v):
    cj=[]
    for i,x in enumerate(XS):
        if i==0:
            # Donde se sienta cada noche: más hondo atrás, y el frente vencido.
            hund=((25,10,185,250,58 if v>1 else 30),(10,-260,200,120,27 if v>1 else 0))
            rodar=24 if v>1 else 6
        elif i==1:
            hund=((-60,70,210,240,12),)
            rodar=4
        else:
            hund=((40,60,220,240,7),)
            rodar=2
        def cuerpo(p,i=i):
            # Ningún cojín queda alineado del todo con su vecino.
            a=np.radians((.9,-.5,.6)[i])
            x,z=p[...,0],p[...,2]
            p[...,0]=x*np.cos(a)-z*np.sin(a)
            p[...,2]=x*np.sin(a)+z*np.cos(a)
            return p
        c=Cojin(550,768,150,np.eye(3),(x+(4,0,-3)[i],ASIENTO,-61+(6,-4,2)[i]),corona=21,panza=10,
                hundidos=hund,rodar=rodar,cuerpo=cuerpo)
        c.poner(o,2.65)
        cj.append(c)
    a=cj[0]
    if v>1:
        # El relleno se fue al frente: la tela del canto sobra y se junta en dos arrugas.
        a.pliegue(o,[(-.42,-.16),(-.55,-.55),(-.66,-.86),(-.7,-.985)],1.55,(.5,.08))
        a.pliegue(o,[(.38,-.1),(.5,-.5),(.62,-.83),(.66,-.985)],1.5,(.5,.1))
        a.pliegue(o,[(-.08,-.42),(.02,-.63),(.0,-.85)],1.25,.4)
        a.pliegue(o,[(.15,.47),(.33,.42),(.5,.5)],1.3,.4)
        a.pliegue(o,[(-.45,.35),(-.27,.47),(-.12,.5)],1.2,.4)
        for u,s0,s1 in ((-.62,.98,.48),(-.46,.95,.62),(.56,.98,.55)):
            a.pliegue_banda(o,u,-1,s0,s1,1.35,(.1,.6))
        # Las otras dos plazas casi no trabajan: una sola huella.
        cj[1].pliegue(o,[(-.5,.1),(-.3,-.05),(-.05,-.02)],1.15,.45)
        cj[2].pliegue(o,[(.25,-.35),(.42,-.55),(.5,-.82)],1.1,.45)
    return cj

def respaldos(o,v):
    cr=[]
    for i,x in enumerate(XS):
        usado=(i==0 and v>1)
        tau=np.radians(9 if usado else (15,14,16)[i])
        R=base((0,np.sin(tau),-np.cos(tau)))
        D,H=440,168
        def cuerpo(p,usado=usado,i=i):
            x,y,z=p[...,0],p[...,1],p[...,2]
            fz=(z+D/2)/D
            if usado:
                # Se resbaló: abajo sale 40 mm y arriba se dobla hacia adelante.
                y=y+40*np.clip(1-fz,0,1.2)**1.6+26*np.clip(fz-.55,0,1)**2*(y/H)
                y=y-16*gauss((z+20)/48)*(y/H)**2*gauss(x/260)
            elif i==1:
                # Encargo 36: al de en medio lo empujan al recargarse desde el asiento
                # usado: la orilla de arriba se dobla un poco hacia adelante a la izquierda.
                y=y+6*np.sin(fz*pi)*(y/H)
                y=y+22*np.clip((fz-.62)/.38,0,1)**2*gauss((x+150)/170)
            else:
                # El de la derecha se ladeó hacia el brazo: la esquina de arriba se aplasta
                # contra él y se dobla hacia adelante; la de la izquierda queda parada.
                y=y+6*np.sin(fz*pi)*(y/H)
                y=y+26*np.clip((fz-.7)/.3,0,1)**2*np.clip((x-120)/155,0,1)**2
                x=x-10*np.clip((fz-.6)/.4,0,1)**2*np.clip((x-150)/125,0,1)
            # Las puntas de arriba ceden con su propio peso.
            y=y-8*np.clip(fz-.7,0,1)*(np.abs(x)/(275))**4*(y/H)
            # El relleno se asienta: la orilla de arriba baja en medio y la de abajo se abomba.
            z=z-16*np.clip((fz-.6)/.4,0,1)**2*gauss(x/210)
            x=x*(1+.035*np.sin(np.clip(fz,0,1)*pi)*(y/H))
            if i==2:
                # Ladeado 4 grados en su plano: la punta de arriba se va hacia el brazo.
                a=np.radians(-4)
                x,z=x*np.cos(a)-z*np.sin(a),x*np.sin(a)+z*np.cos(a)
            return np.stack([x,y,z],axis=-1)
        # Encargo 36: tres huellas distintas (regla 11). El de en medio, corrido a la izquierda.
        hund=(((30,-40,170,140,30),) if usado else
              (((-95,-10,165,150,20),(120,60,120,110,6)) if i==1 else ((60,-70,190,150,10),)))
        z0=300-(0 if not usado else 10)
        o_y=673-(10 if usado else (6 if i==1 else 0))
        c=Cojin((550,550,538)[i],D,H,R,(x+(3,-2,6)[i],o_y,z0),corona=(24,20,27)[i],panza=11,n=5,
                hundidos=hund,cuerpo=cuerpo)
        c.poner(o,2.6)
        cr.append(c)
    if v>1:
        a=cr[0]
        # El doblez donde se apoya la espalda y dos tirones de las esquinas.
        a.pliegue(o,[(-.78,-.12),(-.4,-.03),(.05,-.06),(.5,-.02),(.82,-.1)],1.55,.25)
        a.pliegue(o,[(-.9,.9),(-.72,.66),(-.52,.46)],1.3,.4)
        a.pliegue(o,[(.92,.88),(.76,.7),(.58,.55)],1.25,.4)
        a.pliegue(o,[(-.2,-.55),(.05,-.48),(.3,-.55)],1.15,.45)
        # Encargo 36: el de en medio, la marca del hueco y el doblez de arriba a la izquierda.
        b=cr[1]
        b.pliegue(o,[(-.75,.62),(-.5,.7),(-.22,.66)],1.3,.35)
        b.pliegue(o,[(-.62,-.32),(-.4,-.12),(-.36,.12)],1.15,.45)
        b.pliegue(o,[(.9,.9),(.74,.74),(.56,.66)],1.1,.4)
        # El de la derecha: la arruga en diagonal desde la esquina aplastada.
        d=cr[2]
        d.pliegue(o,[(.88,.82),(.6,.55),(.3,.3),(.05,.18)],1.35,.3)
        d.pliegue(o,[(.94,.62),(.78,.5)],1.15,.4)
        d.pliegue(o,[(-.9,-.55),(-.7,-.7)],1.05,.45)
    return cr

def cojin_suelto(o,v):
    # Recargado en la esquina izquierda: el brazo y el asiento lo aplastan.
    n=np.array([.62,.36,-.70])
    # Girado en su plano: una punta arriba, como queda al dejarlo caer en la esquina.
    R=base(n,(0.75,1,.35))
    def deforma(p,u,t,cara,marg):
        x,y,z=p[...,0],p[...,1],p[...,2]
        if v>1:
            # Hueco donde descansa el codo y puntas de arriba que caen hacia el frente.
            y=y-cara*(cara>0)*34*gauss((u-.18)/.42)*gauss((t-.22)/.45)*marg
            k=np.clip(t-.25,0,1)**2*np.abs(u)**2.5
            z=z-70*k
            y=y+52*k
            x=x*(1+.08*k)
            # Las puntas son tela sin relleno: se adelgazan y se doblan solas.
            esq=(np.abs(u)*np.abs(t))**6
            y=y*(1-.75*esq)
            # La punta de abajo del lado de afuera se dobla contra el asiento.
            k2=np.clip(-t-.3,0,1)**2*np.clip(-u,0,1)**2
            y=y+28*k2
        return np.stack([x,y,z],axis=-1)
    s=Suelto(440,70,R,(-706,650,22),pinza=.15,deforma=deforma,
             apoyos=[((0,1,0),(0,478,0)),((1,0,0),(-831,0,0))])
    s.poner(o,2.55)
    if v>1:
        for pts,w in [([(.93,.9),(.74,.72),(.55,.6)],1.5),([(-.93,.92),(-.76,.7),(-.6,.55)],1.45),
                      ([(.92,-.9),(.75,-.72),(.6,-.62)],1.35),([(-.92,-.88),(-.72,-.66)],1.3),
                      ([(-.35,.1),(-.1,-.05),(.25,-.02),(.5,.15)],1.35),
                      ([(.05,.55),(.2,.42),(.42,.4)],1.25)]:
            s.pliegue(o,pts,w,.4)
    return s

def cobija(o,v):
    """Cobija doblada en cuatro, echada sobre el brazo derecho; una punta resbaló al asiento."""
    # Cuelga por fuera, pasa sobre el brazo y por dentro baja hasta juntarse en el asiento.
    # El brazo derecho ocupa de x=830 a x=1020: por fuera la tela va en x≈1049,
    # por dentro en x≈813, pegada a la cara del brazo que mira al asiento.
    camino=np.array([(1050,236),(1049,380),(1046,520),(1040,612),(1012,662),(950,680),
                     (893,676),(846,664),(821,632),(814,590),(812,548)],float)
    c=curva(camino,100)
    tang=np.gradient(c,axis=0)
    tang/=np.linalg.norm(tang,axis=1,keepdims=True)
    nor=np.c_[tang[:,1],-tang[:,0]]
    s=np.linspace(0,1,len(c))
    ancho=470
    grueso=30
    z0=-170
    caida=np.clip((.3-s)/.3,0,1)     # tramo que cuelga por fuera
    punta=np.clip((s-.8)/.2,0,1)     # lo que se junta sobre el asiento
    def pliegues(w):
        # Encargo 36: tres pliegues de distinto ancho (la fase se deforma a lo ancho),
        # no una onda pareja. Positivo = la tela sale hacia afuera.
        fase=pi*(w*2.2+.3*np.sin(w*1.9+.7))+.9
        return np.sin(fase)+.1*np.sin(2.3*fase+.4)
    def punto(i,w,h,off=0.):
        """Tela en el tramo i, a lo ancho w (-1..1), cara h (+1 afuera, -1 adentro)."""
        w=np.asarray(w,float)
        ci=caida[i]
        # Arriba los pliegues nacen juntos en el canto del brazo; abajo se abren y se hacen
        # hondos: la tela que cuelga sobra a lo ancho y se acomoda en pliegues.
        zz=z0+w*ancho/2*(1+.05*ci)
        # (Pasada 5: cerca de la orilla de enfrente la tela cuelga casi lisa; ahí los
        # pliegues vistos de lado hacían escalones. Los hondos quedan atrás.)
        onda=40*pliegues(w)*ci**1.15*(.3+.7*np.clip((w+.85)/.6,0,1)**2)
        # Por dentro queda metida entre el brazo y el cojín: apenas ondula.
        onda=onda+6*np.sin(w*5+2.2)*punta[i]
        # Sobre el brazo la tela no apoya en las orillas: se redondea y baja un poco.
        arriba=gauss((c[i,0]-950)/90)
        d=h*(grueso/2+off)+onda-14*arriba*np.abs(w)**3
        x=c[i,0]+nor[i,0]*d
        # La orilla de abajo sube donde el pliegue sale y baja donde entra; la esquina de
        # atrás cuelga más porque la cobija se dobló chueca. Sin pico en la de enfrente.
        # (Pasada 4: la caída en diagonal, sumada a los pliegues vistos de canto, hacía
        # escalones; queda en 14 mm. La cresta cuelga 11 mm más que el valle: curvas en S.)
        orilla=(-11*pliegues(w)-14*(w+1)/2)*ci**3
        y=c[i,1]+nor[i,1]*d+orilla
        return np.stack([x+0*w,y+0*w,zz+10*punta[i]*w**2],axis=-1)
    # Sección: rectángulo delgado de orillas redondas.
    k=np.linspace(0,2*pi,64,endpoint=False)
    w=np.clip(np.cos(k)*1.06,-1,1)
    h=np.sin(k)
    secc=[]
    for i in range(len(c)):
        q=punto(i,w,0)
        q=q+np.c_[nor[i,0]*h*grueso/2,nor[i,1]*h*grueso/2,0*h]
        secc.append(q)
    pts=np.array(secc)
    # Encargo 36: sin tapas. La orilla de abajo ya no es plana y el abanico de la tapa
    # se asomaba como un triangulito; las dos puntas quedan abiertas como la tela real.
    o.superficie(pts,2.6,True,False)
    # En el canto de enfrente se ven las capas: va doblada en cuatro.
    # Dos capas, no tres rayas iguales: cada una nace y muere en otro lugar.
    for frac,peso,a,b,fase in ((-.22,1.15,9,len(c)-5,0.),(.2,1.0,24,len(c)-14,1.7)):
        q=[]
        for i in range(a,b):
            p=punto(i,-1.0,frac+.09*np.sin(i*.13+fase))
            q.append(p+np.array([0,0,-3.]))
        o.trazo(np.array(q),peso,(.25,.3))
    # Pliegue que el peso marca sobre el brazo y donde la tela se junta en el asiento.
    o.trazo(np.array([punto(i,.15+.2*np.sin(i*.1),1,2.) for i in range(30,66)]),1.2,.4)
    # Encargo 36: una línea por cresta de pliegue, que nace fina arriba y llega más
    # gruesa a la orilla; cada una empieza a otra altura. Sobre la cresta, por fuera.
    ww=np.linspace(-1,1,400)
    pl=pliegues(ww)
    crestas=ww[1:-1][(pl[1:-1]>pl[:-2])&(pl[1:-1]>pl[2:])&(np.abs(ww[1:-1])<.9)]
    valles=ww[1:-1][(pl[1:-1]<pl[:-2])&(pl[1:-1]<pl[2:])&(np.abs(ww[1:-1])<.9)]
    for k,wv in enumerate(crestas):
        top=(.26,.2,.29)[k%3]
        q=np.array([punto(i,wv,1,4.) for i in range(1,int(top*len(c)))])
        o.trazo(q,1.35-.1*k,(.1,.6))
    # En el fondo de un valle, sólo el tramo de abajo: ahí la tela se dobla hacia adentro.
    for k,wv in enumerate(valles):
        q=np.array([punto(i,wv,1,4.) for i in range(4,int((.12,.16)[k%2]*len(c)))])
        o.trazo(q,1.15,(.1,.65))
    return c

def sofa(v=3):
    o=Dibujo()
    patas(o)
    armazon(o,v)
    asientos(o,v)
    respaldos(o,v)
    cojin_suelto(o,v)
    if v>1:
        cobija(o,v)
    return o
