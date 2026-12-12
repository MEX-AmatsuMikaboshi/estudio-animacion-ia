"""Motor para láminas. Los coeficientes de actuación son decisiones de diseño.
Todas las distancias están en mm, el tiempo en segundos de pantalla.
Ejes del mundo: derecha, altura sobre el suelo, hacia el espectador.
"""
from math import exp, sin, cos, tanh, pi, radians, sqrt
import numpy as np
from numba import njit


def suave(t):
    t = min(1., max(0., t))
    return t*t*(3.-2.*t)


def impulso(datos, t):
    tramos = datos["pasadas"]
    for i, (dur, fuerza, beta, rumbo) in enumerate(tramos):
        if t < dur:
            break
        t -= dur
    fase = min(t/dur, 1.)
    return fuerza*sin(pi*fase), beta, rumbo, fase


def base(a, b, c):
    # Tres direcciones ortogonales. El balanceo no cambia las medidas del papel.
    a, b, c = map(radians, (a, b, c))
    largo = np.array([cos(a)*cos(c), -sin(a), cos(a)*sin(c)])
    fondo = np.array([-sin(c), 0., cos(c)])
    arriba = np.array([sin(a)*cos(c), cos(a), sin(a)*sin(c)])
    return np.array([largo, cos(b)*fondo+sin(b)*arriba, -sin(b)*fondo+cos(b)*arriba])


def acortar(h, distancia, eje, flexible=False):
    # Corrección por longitud de arco. Restar la proyección perdida al curvarse.
    subidas = np.diff(h, axis=eje)
    if flexible:
        subidas = distancia*np.tanh(subidas/distancia)
    merma = distancia - np.sqrt(np.maximum(distancia**2-subidas**2, 0.))
    merma = np.cumsum(merma, axis=eje)
    merma = np.insert(merma, 0, 0., axis=eje)
    return merma - np.take(merma, [h.shape[eje]//2], axis=eje)


def doblar(u, v, largo, ancho, h, flexible=False):
    x = u*largo/2 - acortar(h, largo/(u.shape[1]-1), 1, flexible)
    z = v*ancho/2 - acortar(h, ancho/(u.shape[0]-1), 0, flexible)
    return np.stack([x,z,h], axis=-1)


def primera_prueba(datos, tamano_mm, peso_g, rigidez):
    """Devuelve por cuadro la superficie en 3D y el estado de la caída.
    tamano_mm = (largo, ancho), peso_g es la masa total. Rigidez relativa
    a la hoja de prueba (1). No hay dibujos, cámara ni objetos aquí.
    """
    largo, ancho = tamano_mm
    if min(largo, ancho, peso_g, rigidez) <= 0:
        raise ValueError("Tamaño, peso y rigidez deben ser positivos.")
    u, v = np.meshgrid(np.linspace(-1.,1.,85), np.linspace(-1.,1.,61))
    carga = peso_g * 1.e6 / (largo*ancho*80)
    rapidez = carga**.36
    flex = (1./rigidez)**.45
    paso = 1/(datos["fps"]*12)
    x, y, z = datos["suelta"]
    vx = vy = vz = 0.
    alabeo, cabeceo, giro = 0., -10., -16.
    terminal = datos["descenso"]*rapidez
    cuadros = []
    for k in range(7*datos["fps"]*12):
        t = k*paso-datos["pausa_inicial"]
        if t > 0 and y > -85.:
            tiempo = t*rapidez
            aire, meta_b, meta_g, fase = impulso(datos, tiempo)
            suelo = suave((y+36)/90)
            alabeo = 31*aire*suelo
            cabeceo = meta_b*suelo
            giro = meta_g
            # Caída frenada según la rapidez. El giro al final de cada
            # planeo produce un alivio breve del peso.
            g = datos["gravedad_escena"]*rapidez**2
            alivio = .87*exp(-((fase-.88)/.19)**2)
            vy += paso*g*(1.-alivio-(vy/terminal)**2)
            vx += paso*(aire*datos["planeo"]*rapidez*suelo-vx)*11*rapidez
            x += vx*paso
            y -= vy*paso
            z += vz*paso
        if k%12:
            continue
        arco = 17*flex*suave((y+12)/80)
        h = arco*(u**2-.33)+2*v*v
        malla = doblar(u, v, largo, ancho, h) @ base(alabeo, cabeceo, giro)
        malla += (x, y, z)
        malla[:,:,1] = np.maximum(malla[:,:,1], 0.)
        cuadros.append((malla, [t+datos["pausa_inicial"],x,y,z,alabeo,cabeceo,giro,arco]))
        if y <= -85.:
            break
    return cuadros


def camara(datos, xyz):
    c = datos["camara"]
    a = radians(c["elevacion"])
    x, y, z = np.moveaxis(xyz, -1, 0)
    prof = sin(a)*(y-305) + cos(a)*z
    zoom = c["escala"] / (1 - prof/c["distancia"])
    return np.stack((c["origen"][0]+zoom*x,
                     c["origen"][1]-c["escala"]*305*cos(a)
                     - zoom*(cos(a)*(y-305)-sin(a)*z), prof), axis=-1)

def empuje(datos, t):
    """Suma de pulsos de sustentación. El alabeo se adelanta al centro."""
    anterior = 0.
    alivio = 0.
    lado = prof = 0.
    for dur, f, b, g, pico, donde, viento, *sesgo in datos["pasadas"]:
        fase = (t-anterior)/dur
        alivio += pico*exp(-((fase-donde)/.19)**2)
        if 0<=fase<1:
            lado = f*sin(pi*fase)*(1.+sesgo[0]*cos(pi*fase) if sesgo else 1.)
            prof = viento*sin(pi*fase)
            meta_b, meta_g = b,g
        anterior += dur
    if t>=anterior:
        meta_b, meta_g=0.,g
    return lado,prof,meta_b,meta_g,alivio


def muelle(pos, vel, objetivo, hz, freno, dt):
    # Un borde suelto conserva parte de su velocidad al invertirse el empuje.
    vel += ((objetivo-pos)*hz*hz - 2*freno*hz*vel)*dt
    return pos+vel*dt,vel


def forma(u,v,largo,ancho,flex,arco,torsion,cola,vuelo,ondas,fina):
    # Un arco, una torsión diagonal y un contragiro en los extremos.
    h = arco*(u**2-.34) + torsion*u*v + cola*(u**3-.58*u)
    h += (4.5*flex*vuelo)*(v**2-.35)*(1+u*.55)
    # Pequeña memoria del enrollado en una esquina y una orilla menos tensa.
    memoria = 9*(.5+.5*u)**8*(.5+.5*v)**4+3*(.5-.5*u)**7
    h += memoria+ondas
    m = doblar(u,v,largo,ancho,h,fina)
    return m,memoria


def movimiento(datos, tamano_mm, peso_g, rigidez):
    """Recalcula el recorrido y la flexión. Usa el mismo motor para las dos láminas.
    tamano_mm = (largo, ancho), peso_g en gramos, rigidez relativa (carta = 1).
    Devuelve una malla por cuadro y sus datos de vuelo, sin dibujar nada.
    """
    if datos.get("version",1)==1:
        return primera_prueba(datos,tamano_mm,peso_g,rigidez)
    largo,ancho = tamano_mm
    if min(largo,ancho,peso_g,rigidez)<=0:
        raise ValueError("Tamaño, peso y rigidez deben ser positivos.")
    final = datos['version']>=4
    fina = datos["version"]>=3
    u,v = np.meshgrid(np.linspace(-1.,1.,85),np.linspace(-1.,1.,61))
    carga = peso_g*1.e6/(largo*ancho*80)
    rapidez = carga**.31*datos.get('ritmo',1.)
    flex = (1./rigidez)**(.26 if final else .29 if fina else .39)
    ritmo = rapidez*(279.4/largo)**.4
    blandura=max(0.,flex-1.) if final else 0.
    paso = 1/(datos["fps"]*12)
    x,y,z = datos["suelta"]
    vx=vy=vz=0.
    a,b,c = (6.,-13.,-17.) if fina else (8.,-10.,-16.)
    arco,torsion,cola = -9.,5.,-6.
    va=vb=vc=da=db=dc=0.
    terminal = datos["descenso"]*rapidez
    cuadros=[]
    for k in range(7*datos["fps"]*12):
        t=k*paso-datos["pausa_inicial"]
        tiempo=max(0.,t)*ritmo
        if t>0:
            aire,prof,meta_b,meta_g,alivio=empuje(datos,tiempo)
            if final:
                aire*=.35+.65*suave(tiempo/.14)
                # Un pliegue hondo reduce el planeo. La inclinación también
                # deriva en profundidad en proporción a la flexibilidad.
                aire/=1.+.48*blandura*(1.+.36*tanh(arco/15.))
                prof-=blandura*2.35*b
                meta_b*=1.-.22*blandura
                meta_g+=.23*blandura*a
            suelo=suave((y+12)/115)
            g=datos["gravedad_escena"]*rapidez**2
            vy+=paso*g*(1.-alivio*suelo-vy*abs(vy)/terminal**2)
            vx+=paso*(aire*datos["planeo"]*rapidez*suelo-vx)*(10+14*(1.-suelo))*ritmo
            vz+=paso*(prof*rapidez*suelo-vz)*9*ritmo
            x+=vx*paso
            y-=vy*paso
            z+=vz*paso
            dt=paso*ritmo
            if fina:
                # Pequeña guiñada tardía, al quedar casi sin avance.
                meta_b+=datos.get("giro_inicial",17)*exp(-((tiempo-.655)/.159)**2)
            a,va=muelle(a,va,(30 if fina else 32)*empuje(datos,tiempo+(.111 if fina else .128))[0],19,.77,dt)
            b,vb=muelle(b,vb,meta_b,6.6 if final else 7.1,.72,dt)
            c,vc=muelle(c,vc,meta_g,5.6,.78,dt)
            daire = (vy/terminal)**2
            arco,da=muelle(arco,da,24*daire-13*alivio,18./flex**.4,.54,dt)
            torsion,db=muelle(torsion,db,10*tanh(va/94)+6*tanh(vb/92),13,.56,dt)
            cola,dc=muelle(cola,dc,18*aire+13*tanh(va/112),15,.55,dt)
        if k%12:
            continue
        vuelo=suave((y+24)/95)
        ondas=0.
        if fina:
            vuelo = suave((y+15)/55)
            ondas = ondular(u,v,tiempo,flex,vuelo,arco,torsion)

        m,memoria=forma(u,v,largo,ancho,flex,arco*flex*vuelo,torsion*flex*vuelo,
                        cola*flex*vuelo,vuelo,ondas,fina)
        if fina:
            n=30 if flex<=1.1 else 60
            m=relajar(m,largo/84,ancho/60,n*2 if final else n,final)
        ang=(a*vuelo,b*vuelo,c)
        m = m @ base(*ang) + (x,y,z)
        if fina:
            if m[:,:,1].min()<=0:
                cuadros.extend(asentar(datos,cuadros,m,memoria,u,v,largo,ancho,flex,ritmo,
                                        t+datos["pausa_inicial"],x,z,ang,arco*flex*vuelo))
                break
        else:
            m[:,:,1]=np.maximum(m[:,:,1],np.maximum(0,memoria-.65))
        cuadros.append((m,[t+datos["pausa_inicial"],x,y,z,*ang,arco*flex*vuelo]))
        if y<-30.:
            break
    return cuadros

def ondular(u,v,t,flex,vuelo,arco,torsion):
    # Ondas fijas en el material. La parte de la orilla que recibe el aire
    # cambia con la torsión. Sólo las láminas muy blandas forman pliegues hondos.
    blanda=max(0.,flex-1.)
    h=(.9+blanda*2.1)*np.sin(4.7*u+2.5*v+.4)*v**3
    h+=1.1*np.cos(4*v-1.9*u)*u**4
    h+=vuelo*(2.5*np.sin(4.3*u+1.1*v-5.2*t)*(.2+v*v)+.2*torsion*v*v*u)
    h+=blanda*(4.6*np.cos(7.9*u-.7*v+.5)*(.58+v*v)*(.74+.26*vuelo)
               +3.35*np.sin(8.6*v+u)*u**4+1.7*np.cos(12*u+4*v)*v**4)
    h+=blanda*vuelo*(4.2*np.sin(6.1*v+1.9*u+4.7*t)+4.1*np.sin(5.7*u-3.5*t)*v)
    return h


def asentar(datos,cuadros,m,memoria,u,v,largo,ancho,flex,ritmo,t,x,z,ang,arco):
    """Contacto progresivo [DECISIÓN DE DISEÑO]. Se conserva el movimiento
    de cada punto al primer roce. Se amortigua el deslizamiento y se propaga
    una última flexión desde el extremo de apoyo al extremo libre.
    """
    cfg=datos["contacto"]
    fps=datos["fps"]
    previa,ant=cuadros[-1]
    vel=(m-previa)*fps/ritmo
    vx,vz,vc=(np.array([x,z,ang[2]])-np.array([ant[1],ant[3],ant[6]]))*fps/ritmo
    atras=max(0.,flex-1.)
    h0=m[:,:,1].copy()
    primer=np.unravel_index(np.argmin(h0),h0.shape)
    distancia=np.hypot((u-u[primer])*largo,(v-v[primer])*ancho)
    distancia/=distancia.max()
    onda=ondular(u,v,0.,flex,0.,0.,0.)
    reposo=np.maximum(0.,memoria+onda-1.45)
    marca=np.array([0.,0.])
    for i in range(1+int(np.ceil(cfg["reposo_s"]*fps/ritmo))):
        dt=min(cfg["reposo_s"],i*ritmo/fps)
        freno=cfg["freno"]/(1+.12*atras)
        recorrido=(1.-exp(-freno*dt))/freno
        giro=ang[2]+vc*recorrido
        # Arrastre local y tope blando. Ningún punto pasa por debajo del piso.
        libre=h0+np.clip(vel[:,:,1],-485,95)*recorrido-340*(dt-recorrido)
        holgura=libre-reposo
        alto=reposo+np.where(holgura>=9,holgura,np.maximum(holgura+9,0.)**2/36)
        fase=dt-cfg["desfase_s"]*distancia
        impulso=np.exp(-((fase-.195)/.089)**2)*suave(dt/.14)
        pulso=cfg["pulso_mm"]*(.22+.78*distancia**2)*impulso
        pulso*=.84+.16*np.cos(4*u+2*v)
        # Concentrar la onda hacia el extremo que todavía está libre.
        libre_extremo=np.clip((distancia-.25)/.65,0.,1.)**1.6
        alto+=np.maximum(0.,pulso*libre_extremo-.1)*(1-suave((dt-.52)/.16))
        pestana=6.5*np.exp(-((dt-.46)/.11)**2)*((1+u)*.5)**6*((1+v)*.5)**2
        alto+=np.maximum(0.,pestana-.18)*(1-suave((dt-.58)/.14))
        # Restituir la proyección horizontal perdida por la flexión. Fundir
        # durante tres dibujos para conservar la última torsión de vuelo.
        nueva=doblar(u,v,largo,ancho,alto,True) @ base(0,0,giro)
        if i==0:
            diferencia=m[:,:,[0,2]]-[x,z]-nueva[:,:,[0,2]]
        nueva[:,:,[0,2]]+=diferencia*(1-suave(dt/.135))
        nueva[:,:,[0,2]]+=[x+vx*recorrido,z+vz*recorrido]
        if i==0:
            marca=nueva[primer][[0,2]].copy()
        else:
            # El primer apoyo retiene parte del deslizamiento del resto.
            marca+=(np.array([vx,vz])/fps/ritmo)*.30*exp(-freno*dt)
            nueva[:,:,[0,2]]+=(marca-nueva[primer][[0,2]])*.65
        if datos["version"]>=4:
            ajustada=nueva.copy()
            # Intercalar el límite del piso con el ajuste de longitud.
            for _ in range(10):
                relajar(ajustada,largo/84,ancho/60,10,True)
                ajustada[:,:,1]=np.where(alto==0.,0.,np.maximum(0.,ajustada[:,:,1]))
        else:
            ajustada=relajar(nueva.copy(),largo/84,ancho/60,24 if flex<1.1 else 48)
            ajustada[:,:,1]=alto
        nueva=ajustada
        centro=nueva[30,42]
        a,b=ang[0]*(1-suave(dt/.27)),ang[1]*(1-suave(dt/.27))
        yield nueva,[t+i/fps,*centro,a,b,giro,arco*(1-suave(dt/.31))]



@njit
def relajar(m,dx,dz,veces=26,final=False):
    """Proyectar las distancias de trama, urdimbre y diagonales. La función
    conserva el centro de masa y distribuye la tensión por la lámina.
    """
    diag=sqrt(dx*dx+dz*dz)
    filas,columnas=m.shape[:2]
    ortogonal=.7 if final else .49
    sesgo=.09 if final else .16
    for it in range(veces):
        for j in range(filas):
            y=j if it%2==0 else filas-1-j
            for i in range(columnas):
                x=i if it%2==0 else columnas-1-i
                for a,b,l,peso in ((1,0,dx,ortogonal),(0,1,dz,ortogonal),(1,1,diag,sesgo),(-1,1,diag,sesgo)):
                    if x+a>=columnas or x+a<0 or y+b>=filas:
                        continue
                    u=m[y,x,0]-m[y+b,x+a,0]
                    v=m[y,x,1]-m[y+b,x+a,1]
                    w=m[y,x,2]-m[y+b,x+a,2]
                    f=peso*(1.-l/sqrt(u*u+v*v+w*w+1.e-14))
                    m[y,x,0]-=f*u
                    m[y,x,1]-=f*v
                    m[y,x,2]-=f*w
                    m[y+b,x+a,0]+=f*u
                    m[y+b,x+a,1]+=f*v
                    m[y+b,x+a,2]+=f*w
    return m
