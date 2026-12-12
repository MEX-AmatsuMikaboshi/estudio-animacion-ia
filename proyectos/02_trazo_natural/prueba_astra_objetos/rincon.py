"""El rincón comparte los muebles, el piso y una sola cámara."""
from tinta import Dibujo, np, curva, aro, anillo, dibujar, pi
from recamara import gauss

def lampara(o):
    # Cerámica con motivos en pétalos, orientada hacia el cuarto.
    perfil=[(0,58),(6,61),(11,58),(14,49),(32,62),(64,74),(89,71),(121,51),
            (135,34),(149,29),(164,29),(168,35),(174,33),(176,21)]
    o.torno(0,0,perfil,2.42,[(1,1.2),(3,1.6),(10,1.44),(12,1.66)])
    def pintar(t,h):
        r=np.interp(h,*np.array(perfil).T)+.33
        return np.c_[r*np.cos(t),h,r*np.sin(t)]
    for y in [35,42,101,109]:
        a=np.linspace(0,2*pi,130)
        o.trazo(pintar(a,a*0+y),1.44,0)
    for j in range(14):
        a=np.linspace(0,2*pi,39)
        t=j*pi/7
        o.trazo(pintar(t+.136*np.cos(a),75+20*np.sin(a)-3*np.cos(a)),1.69,.04)
        o.trazo(pintar(t+.184+.044*np.cos(a),60+9*np.sin(a)),1.16,.05)
    o.torno(0,0,[(176,16),(240,16)],2.24)
    o.torno(0,0,[(212,144),(221,144),(390,89),(397,89)],2.68,[(1,1.46),(2,1.48)])
    o.trazo(aro((0,397.2,0),83),1.24,0)
    for x in [-121,-117,101]:
        o.gesto([(x,223,-np.sqrt(144**2-x*x)),(.87*x,277,-np.sqrt(126**2-(x*.87)**2)),
                 (.8*x,312,-np.sqrt(114**2-(x*.8)**2))],1.1,.32)
    o.trazo([(76,217,-18),(76,156,-18)],1.61,0)
    o.torno(76,-18,[(149,3),(153,6),(158,5),(161,2)],1.6)

def cortina(o):
    # Paño recogido. Las líneas convergen en la tira y vuelven a abrirse abajo.
    def pos(u,y):
        u,y=np.broadcast_arrays(u,y)
        k=np.minimum(1,abs(y-1076)/622)**.79
        x=-1215+(9+34*k)*np.sin(u*pi*7+.79*k)+97*gauss((y-665)/192)
        x+=16*np.cos(u*13+.32*k)
        z=584+44*k+(u-.5)*(118+371*k)+46*np.sin((y-1076)/181)*k
        h=y+np.maximum(0,1-(y-585)/238)*(29*np.cos(14*u)+7*np.sin(u*9)+31*u)
        return np.stack([x,h,z],axis=-1)
    o.superficie(pos(*np.meshgrid(np.linspace(0,1,115),np.linspace(585,1830,121))),2.27)
    for u,h,b in [(.014,593,1030),(.13,622,880),(.206,740,1050),(.273,1105,1462),
                  (.528,585,1009),(.543,1112,1580),(.715,700,871),(.798,587,1019),
                  (.897,1092,1600),(.93,940,1061),(.108,1150,1751)]:
        a=np.linspace(0,1,77)
        o.trazo(pos(u+.035*np.sin(a*pi),h+(b-h)*a),1.72,.3)
    o.trazo(pos(np.linspace(0,1,124),604),1.64,.035)
    o.caja((-1192,1077,588),(142,51,213),24,2.03,1.38,bisel=12,
           deformar=lambda p:p+np.stack([p[...,0]*0,p[...,2]*.08,p[...,0]*0],axis=-1),div=8)
    for j in (1057,1093):
        o.gesto([(-1126,j-4,503),(-1120,j,578),(-1120,j+5,663)],1.21,.28)

def planta(o):
    # Maceta en el alféizar. Cada hoja nace en el mismo tiesto.
    o.torno(0,0,[(0,56),(9,58),(111,74),(118,79),(138,79),(143,76),(143,67),(124,65)],
            2.31,[(1,1.33),(3,1.51),(6,1.68)])
    for y in (37,48):
        o.trazo(aro((0,y,0),59+y*.15),1.47,0)
    for i,(x,y,z) in enumerate([(49,271,105),(86,107,-135),(-9,343,-42),(-8,216,-175),
                                (-24,276,73),(25,187,177),(136,135,67),(71,319,-4),
                                (108,205,121),(2,275,-114),(-19,392,78),(67,243,-65)]):
        t=np.linspace(0,1,41)[:,None]
        vec=np.array([x,0,z])/np.hypot(x,z)
        dir=np.cross(vec,[0,1,0])
        eje=t**1.6*[x,0,z]+(127+t*(y-127)+np.sin(t*pi)*min(74,160-y*.28))*[0,1,0]
        r=(15+i%4*4)*np.sin(pi*t**1.15)**.94
        hoja=[eje+r*(j*dir+(1-abs(j))*.31*vec) for j in [-1,0,1]]
        o.superficie(hoja,1.89)
        o.trazo(hoja[1][4:-5],1.26,.35)

def ventana(o):
    # Bastidor corredizo en el muro lateral, con un antepecho profundo.
    o.caja((-1307,686,-38),(241,46,1544),4,2.16,1.43)
    for z in (-747,-82,-40,692):
        o.caja((-1345,1370,z),(56,1328,34),4,1.93,1.14)
    for z in (-429,281):
        o.caja((-1345,856,z),(54,29,650),3,1.79,1.15)
    for z in [-648,-217,223]:
        y=927+(z+683)%114
        o.trazo([(-1346,y,z),(-1346,y+176,z+108)],1.09,.28)
    for z in (-733,-410,117,536):
        o.trazo([(-1461,713,z),(-1461,1960,z)],1.51,0)
    for h in (906,1359):
        o.trazo([(-1461,h,-720),(-1461,h,718)],1.39,0)
    # Vistas parciales de las azoteas por el vidrio, de línea más delgada.
    for x,z1,z2,h in ((-2490,-1510,1255,899),(-2490,1255,1960,964)):
        for dh in (0,33):
            o.trazo([(x,h+dh,z1),(x,h+dh,z2)],1.05,.03)
        o.trazo([(x,600,z2),(x,h+33,z2)],1.05,0)
    # Un tinaco al otro lado de la calle.
    o.torno(-2560,822,[(926,156),(944,169),(1112,165),(1153,158),(1211,84),
                       (1223,81),(1229,92),(1242,92)],1.35,[(3,1.1),(5,1.1)])
    for h in (976,1001,1080,1107):
        o.trazo(aro((-2560,h,822),169),.97,0)
    cortina(o)
    tiesto=Dibujo()
    planta(tiesto)
    o.juntar(tiesto,(-1249,709,183))

def tapete(o):
    # Tejido bajo, desviado un poco respecto de la junta de las losetas.
    def paño(x,z):
        x,z=np.broadcast_arrays(x,z)
        return np.stack([x+5*np.sin(z/135),4+3*gauss((x-214)/68)*gauss((z-332)/122),
                         z+5*np.cos(x/67)],axis=-1)
    o.superficie(paño(*np.meshgrid(np.linspace(-305,305,60),np.linspace(-669,669,80))),1.81)
    for s in (-1,1):
        x=np.linspace(-302,302,60)
        for d in (652,630,621,556,533):
            o.trazo(paño(x,d*s),1.3 if d!=621 else 2,.01)
        for i in range(11):
            u=i*54-270
            o.trazo(paño(np.array([u-25,u,u+25,u,u-25]),s*np.array([587,612,587,564,587])),1.41,.05)
        for j in range(36):
            a=-299+j*17
            for dx in (-4,0,4):
                x0=a+dx
                o.gesto([paño(x0,s*667),paño(x0+4,s*688),paño(x0+dx+s*9,s*(707+j%3*3))],1.25,(0,.34))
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
    o.juntar(luz,(1108,534,931))
    cable=curva([(1108,558,976),(1112,541,1007),(1081,512,1047),(1073,367,1063),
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
    for j in range(-2,5):
        x=475*j-125
        o.trazo([(x,0,-2240),(x,0,1091)],1.21,.026)
    for z in range(1017,-2220,-475):
        o.trazo([(-1355,0,z),(2720,0,z)],1.23,.027)
    for x,z in ((714,-904),(-714,-904),(-751,998),(751,998),(925,644),(1337,644),(1337,992)):
        for i in range(3):
            o.gesto([(x-66-10*i,0,z-15+11*i),(x-8,0,z-6+11*i),(x+44,0,z+7+11*i)],1.69,.25)
    ventana(o)
    tap=Dibujo()
    tapete(tap)
    o.juntar(tap,(1134,0,-257),3)
    for k,x,z,a in ((-1,1032,-247,21),(1,1201,-293,-4)):
        pie=Dibujo()
        pantufla(pie,k)
        o.juntar(pie,(x,5,z),a)
    return o

def escena(cama,buro):
    return dibujar(cuarto(cama,buro),(28,13.5),(1920,1080),centro=(216,473,0),
                   dist=4700,foco=2660,grosor=.87)
