"""El rincón comparte los muebles, el piso y una sola cámara."""
from tinta import Dibujo, np, curva, aro, anillo, dibujar, pi
from recamara import gauss

def lampara(o):
    # Cerámica con motivos en pétalos, orientada hacia el cuarto.
    perfil=[(0,42),(.4,55),(6,61),(11,58),(14,49),(32,62),(64,74),(89,71),(121,51),
            (135,34),(149,29),(164,29),(168,35),(174,33),(176,21)]
    o.material="barro"
    o.torno(0,0,perfil,3.15,[(1,1.55),(2,1.2),(4,1.52),(11,1.44),(13,1.66)])
    def pintar(t,h):
        r=np.interp(h,*np.array(perfil).T)+.33
        return np.c_[r*np.cos(t),h,r*np.sin(t)]
    for y in [35,43,102,111]:
        a=np.linspace(0,2*pi,130)
        o.trazo(pintar(a,a*0+y),1.44,0)
    for j in range(10):
        a=np.linspace(0,2*pi,39)
        t=j*pi/5
        o.trazo(pintar(t+.194*np.cos(a),75+20*np.sin(a)-3*np.cos(a)),1.45,.04)
        o.trazo(pintar(t+.30+.049*np.cos(a),60+9*np.sin(a)),1.16,.05)
    o.material="madera"
    o.torno(0,0,[(176,16),(240,16)],2.24)
    o.torno(0,0,[(212,144),(221,144),(390,89),(397,89)],2.68,[(1,1.46),(2,1.48)])
    o.trazo(aro((0,397.2,0),83),1.24,0)
    for x in [-121,-117,101]:
        o.gesto([(x,223,-np.sqrt(144**2-x*x)),(.87*x,277,-np.sqrt(126**2-(x*.87)**2)),
                 (.8*x,312,-np.sqrt(114**2-(x*.8)**2))],1.1,.32)
    o.trazo([(76,217,-18),(76,156,-18)],1.61,0)
    o.torno(76,-18,[(149,3),(153,6),(158,5),(161,2)],1.6)

def cortina(o):
    # El borde libre se recoge hacia la pared. La anchura cambia poco dentro del nudo.
    o.material="tela"
    def pos(u,y,extra=0):
        u,y=np.broadcast_arrays(u,y)
        v=(y-1082)/np.where(y<1082,458,756)
        k=np.minimum(1.42,abs(v)**.86)
        a=u*4.83*pi+.19*np.sin(4*u)+.5*k+.38*v
        x=-1114+(4+16*k)*np.sin(a)+21*np.maximum(0,-v)**1.4
        z=564+(u-.5)*(108+377*k)-113*k+18*np.sin(4*v)-.41*(4+16*k)*np.sin(a)
        # Curva continua hasta los dos extremos del bajo.
        h=y+np.clip((874-y)/284,0,1)*(21*np.sin(a-.2)+31*u-8*np.cos(7*u))
        return np.stack([x+extra,h,z],axis=-1)
    u=np.linspace(0,1,217)
    o.superficie(pos(*np.meshgrid(u,np.linspace(584,2032,189))),2.98)
    for u0,h,b,an,d in [(.046,408,919,1.75,-.022),(.212,515,1066,2.05,.024),
            (.318,403,905,1.71,.04),(.424,738,1060,1.46,-.041),
            (.609,423,1052,2.24,.013),(.66,880,993,1.29,.026),
            (.831,408,830,1.77,.046),(.94,820,1068,1.46,-.052),
            (.124,1107,1610,2.05,-.033),(.29,1113,1448,1.42,-.04),
            (.538,1102,1844,2.02,.031),(.693,1157,1368,1.38,.049),
            (.836,1096,1618,1.74,-.041)]:
        h=584+(h-401)*.73 if h<1070 else h
        b=584+(b-401)*.73 if b<1067 else b
        t=np.linspace(0,1,90)
        o.trazo(pos(u0+d*np.sin(t*pi),h+(b-h)*t,3),an,(.14,.46))
    o.trazo(pos(u,605,2.4),1.38,.06)
    o.material="madera"
    # Lazo de tela. Banda combada, dos puntas de distinta longitud, nudo pellizcado.
    t,h=np.meshgrid(np.linspace(0,2*pi,124,endpoint=False),np.linspace(-1,1,18))
    def banda(t,h):
        return np.stack([-1114+(29+4*h*h)*np.cos(t),
             1081+h*(24-9*np.cos(t+.65))+15*np.sin(t)-8*np.cos(t)+3*np.sin(2*t+h),
             563+(65+5*h*h)*np.sin(t)],axis=-1)
    o.superficie(banda(t,h),2.36,True)
    o.trazo(banda(np.linspace(-1.12,1.08,60),np.linspace(.42,.62,60))+[3,0,0],1.27,.28)
    for k in (-1,1):
        def cabo(u,t):
            r=10+9*t+3*np.sin(3*pi*t)
            z=537+k*(20*np.sin(t*pi)+19*t)+r*u
            y=1066-t*(123+24*k)+u*10*t*k+4*t*np.sin(2.7*u)
            x=-1066+20*t-8*u*u+11*np.sin(t*7+k)+11*u*t
            return np.stack([x,y,z],axis=-1)
        o.superficie(cabo(*np.meshgrid(np.linspace(-1,1,22),np.linspace(0,1,34))),1.96)
        o.trazo(cabo(np.linspace(-.4,.14,50),np.linspace(.084,.74,50))+[3,0,0],1.21,.32)
    def nudo(p):
        p[...,1]+=.37*p[...,2]+.004*p[...,2]**2
        p[...,0]+=4*np.sin(p[...,1]/10)
        return p
    o.caja((-1076,1068,538),(43,48,43),19,2.16,0,bisel=16,deformar=nudo,div=9)
    o.gesto([(-1054,1057,525),(-1054,1062,535),(-1051,1078,543)],1.32)

def planta(o):
    # Maceta en el alféizar. Cada hoja nace en el mismo tiesto.
    o.material="barro"
    o.torno(0,0,[(0,56),(9,58),(111,74),(118,79),(138,79),(143,76),(143,67),(124,65)],
            2.31,[(1,1.33),(3,1.51),(6,1.68)])
    for y in (37,48):
        o.trazo(aro((0,y,0),59+y*.15),1.47,0)
    o.material="hoja"
    for i,(x,y,z) in enumerate([(6,352,44),(-27,202,-155),(58,199,141),
            (12,301,-86),(16,172,190),(61,119,-112),(4,284,119),(100,106,15)]):
        t=np.linspace(0,1,58)[:,None]
        vec=np.array([x,0,z])/np.hypot(x,z)
        lado=np.cross(vec,[0,1,0])
        eje=(.1+.9*t**1.4)*[x,0,z]+(130+t*(y-130)+np.sin(t*pi)*(98-y*.19))*[0,1,0]
        r=(18+(i%3)*5)*np.sin(pi*t**1.02)**.85
        o.superficie([eje+r*(j*(.64*lado+[0,.38,.21])+(1-abs(j))*.3*vec) for j in [-1,0,1]],1.84)
        if i in (0,2,3,7):
            o.trazo((eje+.31*r*vec)[4:-9]+[1,1,-1],1.08,.31)

def ventana(o):
    # Hueco en el muro. El cristal queda libre entre guía inferior, traslape y cierre.
    o.material="vidrio"
    o.caja((-1301,681,-121),(247,52,1680),8,2.42,1.35)
    for x,z,w in [(-1372,-528,784),(-1325,268,790)]:
        for k in (-1,1):
            o.caja((x,1390,z+k*(w-35)/2),(36,1332,35),3,1.92,1.03)
        for h in (752,2048):
            o.caja((x,h,z),(36,53,w-54),3,1.88,1.03)
        o.caja((x,715,z),(44,16,w+4),3,1.75,0)
        o.caja((x,1249,z),(22,25,w-56),3,1.64,.97)
        for dx,dy in ((0,0),(58,12)):
            a=z-(275 if z>0 else 50)+dx
            o.trazo([(x,1012+dy,a),(x,1217-dx*.78,a+97-dx*.66)],1.08 if not dx else .87,.36)
    o.caja((-1299,998,-113),(21,115,37),6,1.85,1.24)
    o.tubo(curva([(-1297,1031,-114),(-1267,1027,-115),(-1268,987,-112),(-1274,958,-112)]),
           8,1.95,eje=(0,0,1))
    for z in (-945,696):
        o.caja((-1371,1390,z),(106,1366,43),4,2.1,1.12)
    o.caja((-1371,2087,-124),(106,53,1685),4,2.13,1.14)
    o.tubo(np.linspace((-1125,2045,-1050),(-1125,2045,880),16),14,2.05)
    visillo=Dibujo()
    cortina(visillo)
    o.juntar(visillo,(0,0,-67))
    tiesto=Dibujo()
    planta(tiesto)
    o.juntar(tiesto,(-1265,707,169))

def piso(o):
    # Duela a matajunta. Sugiero sólo tramos, con menos tinta en la zona de paso.
    for j,z in enumerate(range(825,-2840,-276)):
        ini=-1346
        corte=ini+307+(551*j)%1191
        def junta(x0,x1):
            if x1-x0>64:
                o.gesto([(x0,0,z),(x0*.4+x1*.6,0,z+.9),(x1,0,z)],1.11 if j%3 else 1.25,(.23,.27))
        while ini<2750:
            fin=min(corte,2750)
            if (j+int(corte))%3:
                junta(ini,fin)
            else:
                junta(ini,ini+.46*(fin-ini))
                junta(ini+.78*(fin-ini),fin)
            if fin<2750 and not (j==4 and fin<1000):
                o.trazo([(fin,0,z),(fin,0,z+274)],1.14,.13)
            ini=corte
            corte+=1360
    for x,z,largo in [(-1021,-1204,302),(163,-1310,228),(1447,-578,240),
            (1691,376,173),(1803,-1725,326),(-875,-1951,301),(962,-1407,155)]:
        o.gesto([(x,0,z),(x+largo*.47,0,z+4),(x+largo*.73,0,z-2),(x+largo,0,z-3)],1.13,.35)
        o.gesto([(x+51,0,z-11),(x+largo*.51,0,z-6),(x+largo*.71,0,z-9)],.94,.41)

def tapete(o):
    # Tejido bajo, desviado un poco respecto de la junta de las losetas.
    def paño(x,z):
        x,z=np.broadcast_arrays(x,z)
        return np.stack([x+5*np.sin(z/135),4+3*gauss((x-214)/68)*gauss((z-332)/122),
                         z+5*np.cos(x/67)],axis=-1)
    o.superficie(paño(*np.meshgrid(np.linspace(-305,305,60),np.linspace(-669,669,80))),1.81)
    for s in (-1,1):
        x=np.linspace(-302,302,60)
        for d in (649,626,554,537):
            o.trazo(paño(x,d*s),1.3 if d!=621 else 2,.01)
        for i in range(11):
            u=i*54-270
            o.trazo(paño(np.array([u-25,u,u+25,u,u-25]),s*np.array([587,612,587,564,587])),1.41,.05)
        for j in range(23):
            a=-290+j*26+3*np.cos(4*j)
            for dx in (-4,3):
                x0=a+dx
                o.gesto([paño(x0,s*667),paño(x0+4,s*688),paño(x0+dx+s*7+9*np.sin(j),s*(696+j%5*4))],1.25,(0,.34))
        o.trazo(paño(286*s,np.linspace(-653,653,106)),1.25,.015)

def pantufla(o,k):
    # El talón está gastado. La pieza de arriba rodea el empeine y queda abierta por detrás.
    a=np.linspace(0,2*pi,99,endpoint=False)
    def suela(t,y,r):
        return np.stack([r*(48+9*np.sin(t))*np.cos(t)+k*8*np.sin(t),y+3*np.sin(t)+3,131*r*np.sin(t)],axis=-1)
    bordes=[suela(a,y,r) for y,r in [(0,.94),(3,1),(15,1),(19,.94),(19,.8)]]
    o.superficie(bordes,2.21,True,True)
    o.trazo(np.vstack([bordes[2],bordes[2][0]]),1.46,0)
    def punta(u,t):
        u,t=np.broadcast_arrays(u,t)
        z=-42+173*t-8*np.sin(u)**2*(1-t)
        x=(48+9*z/131)*np.sqrt(np.maximum(0,1-(z/131)**2))*np.cos(u)+k*8*z/131
        y=16+3*(t+1)+(67-13*t)*(1-t**2)**.65*np.sin(u)
        return np.stack([x,y,z],axis=-1)
    q=np.linspace(0,pi,51)
    o.superficie(punta(*np.meshgrid(q,np.linspace(0,1,52))),2.41)
    o.superficie([punta(q,0),punta(q,0)+[0,-9,4]],2.31)
    o.trazo(punta(q,.12),1.52,0)
    o.trazo(punta(q,.18),1.08,0)
    o.trazo(suela(np.linspace(3.46,6.12,74),19,.82),1.55,.28)
    for j in [.31,.4]:
        o.trazo(punta(np.linspace(.31,.97,19),j),1.34,.29)

def cuarto(cama,buro):
    o=Dibujo()
    o.juntar(cama)
    o.juntar(buro,(1131,0,818))
    luz=Dibujo()
    lampara(luz)
    o.juntar(luz,(1063,534,900))
    cable=curva([(1063,558,945),(1078,541,1007),(1081,512,1047),(1073,367,1063),
                 (1142,115,1046),(1366,194,1033),(1459,304,1074)])
    o.tubo(cable,2.5,1.31,eje=(1,0,0))
    o.caja((1459,323,1099),(74,121,13),6,1.94,1.28)
    for y in (302,346):
        o.caja((1459,y,1089),(43,34,9),4,1.53,0)
        for s in (-1,1):
            o.trazo([(1459+s*8,y+6,1084),(1459+s*8,y-4,1084)],2.12,0)
    o.caja((1459,303,1079),(34,26,33),7,1.82,1.1)
    # Pisos y muros en perspectiva, también detrás de los muebles.
    o.trazo([(-1370,0,1107),(-1370,2850,1107)],1.83,0)
    o.caja((716,40,1098),(4172,80,18),3,1.98,1.15)
    o.caja((-1360,40,-744),(20,80,3700),3,1.98,1.11)
    piso(o)
    ventana(o)
    tap=Dibujo()
    tapete(tap)
    o.juntar(tap,(1134,0,-257),3)
    for k,x,z,a in ((-1,1032,-247,21),(1,1201,-293,-4)):
        pie=Dibujo()
        pantufla(pie,k)
        o.juntar(pie,(x,5,z),a)
    return o

