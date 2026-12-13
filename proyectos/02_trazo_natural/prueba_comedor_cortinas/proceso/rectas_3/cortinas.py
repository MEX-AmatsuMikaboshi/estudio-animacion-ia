"""Dos cortinas nuevas para la ventana del comedor de Astra (encargo 41).

La tela mide lo mismo en cada altura: donde el paño se junta, los dobleces se
hacen más hondos (regla 14). Debajo del lazo cae derecha (regla 19). Milímetros.
"""
from taller import *

ALTO, BAJO = 2170, 1112        # tubo y ruedo, 31 mm arriba de la repisa
FONDO_TELA = -145
PASOS = 420

def _perfil(u, n, s):
    """Dobleces de ancho desigual, sin repetirse a intervalos exactos."""
    f = u + .042*np.sin(2*pi*u*1.37+1.1*s) + .017*np.sin(2*pi*u*2.9+.6+s)
    return 2*pi*n*f

def _tela(ancho, largo, n, s, y, sesgo, vuelta, t):
    """Un renglón de tela recogido en `ancho`. Busca el fondo del doblez que conserva `largo`."""
    u = np.linspace(0, 1, PASOS)
    a = _perfil(u, n, s) + sesgo*np.sin(2.6*u+.5*s)
    # Unos dobleces nacen arriba y se pierden; otros se forman al acercarse al ruedo.
    hondo = 1 + .34*np.sin(3.1*u*pi+s+2.1*t) + .20*np.sin(13*u+2*s-2.7*t)
    def pos(k):
        x = ancho*u + vuelta*k*hondo*np.sin(2*a)
        z = k*hondo*np.sin(a)
        return x, z
    ini, fin = 0., 120.
    for _ in range(40):
        k = (ini+fin)/2
        x, z = pos(k)
        if np.hypot(np.diff(x), np.diff(z)).sum() < largo:
            ini = k
        else:
            fin = k
    x, z = pos(k)
    return np.c_[x-x[0]*(1-u)-(x[-1]-ancho)*u, np.full(PASOS, y), z]

def pano(s, modo):
    """Devuelve la malla del paño y sus medidas. s=-1 izquierda, s=1 derecha."""
    t = np.linspace(0, 1, 170)
    largo = 1270
    n = 5
    vuelta = .36
    if modo == 'rectas':
        # Corridas a los lados. La derecha quedó un poco más abierta.
        ancho = (338 if s < 0 else 415)*(1+.07*t)+5*np.sin(4*t+s)
        borde = 768+5*np.sin(t*2.6+s)
        lazo = None
    else:
        lazo = .60 if s < 0 else .635
        arriba = t < lazo
        r = np.clip(t/lazo, 0, 1)
        # De arriba al lazo la tela cuelga floja: baja casi derecha y al final se recoge.
        ancho = 150+(660-150)*(1-r**2.5)
        q = np.clip((t-lazo)/(1-lazo), 0, 1)
        ancho = np.where(arriba, ancho, 150+(98+16*s)*(1-np.exp(-q*3.6))+26*q)
        borde = np.where(arriba, 768-34*r**3, 734+25*(1-np.exp(-q*4)))
    filas = []
    for ti, an, bo in zip(t, ancho, borde):
        p = _tela(an, largo, n, s, ALTO-ti*(ALTO-BAJO), .55*np.sin(2.4*ti+s), vuelta, ti)
        p[:, 0] = s*(bo-p[:, 0])
        p[:, 2] += FONDO_TELA
        filas.append(p)
    m = np.array(filas)
    medida = np.linalg.norm(np.diff(m[..., [0, 2]], axis=1), axis=2).sum(1)
    return m, lazo, medida

def cortina(s, modo):
    q = Dibujo()
    q.material = 'cortina'
    m, lazo, _ = pano(s, modo)
    q.superficie(m, 2.3)
    # Costura del ruedo, a 4 cm de la orilla.
    f = int(len(m)*.962)
    q.trazo(m[f]-[0, 0, 2.5], 1.15, 0)
    if lazo is None:
        return q
    k = int(lazo*len(m))
    x0, x1 = m[k, :, 0].min(), m[k, :, 0].max()
    z = m[k, :, 2].min()
    c = np.array([(x0+x1)/2, m[k, 0, 1], z])
    q.material = 'tela'
    # Cinta que abraza la tela y sube hacia el gancho de la pared.
    a = np.linspace(0, 1, 60)
    b = np.c_[x0-9+(x1-x0+18)*a, c[1]+s*16*(a-.5)-13*np.sin(pi*a), z-5-17*np.sin(pi*a)]
    q.superficie([b-19*Y, b+19*Y], 2.1)
    return q
