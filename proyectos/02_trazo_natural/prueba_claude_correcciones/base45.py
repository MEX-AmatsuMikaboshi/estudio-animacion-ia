"""Encargo 45: arranque común de los módulos corregidos.

Cada objeto corregido usa una pluma (`tinta`) y las ayudas de su carpeta original. Como los
módulos se llaman igual entre carpetas, aquí se carga la pluma elegida con el nombre `tinta`
antes que nada, y la carpeta original queda detrás de ésta en la búsqueda, solo para leer.
Nada se escribe en la carpeta original (sin `__pycache__`).
"""
import sys
import importlib.util
from pathlib import Path

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
TRAZO = AQUI.parent


def preparar(pluma, carpeta):
    """`pluma`: archivo de pluma (en esta carpeta o ruta relativa a 02_trazo_natural).
    `carpeta`: carpeta original del objeto, para sus ayudas (piezas, blandos, oficio...)."""
    if 'tinta' not in sys.modules:
        ruta = AQUI / pluma
        if not ruta.exists():
            ruta = TRAZO / pluma
        spec = importlib.util.spec_from_file_location('tinta', ruta)
        m = importlib.util.module_from_spec(spec)
        sys.modules['tinta'] = m
        spec.loader.exec_module(m)
    origen = str(TRAZO / carpeta)
    if origen not in sys.path:
        pos = sys.path.index(str(AQUI)) + 1 if str(AQUI) in sys.path else 0
        sys.path.insert(pos, origen)
    return sys.modules['tinta']


def dar_normales(obj, lejos=60., pegada=4., acuerdo=.9):
    """Regla 24 para marcas que no traen normal (vetas, bisagras, reflejos): toma la cara del
    modelo que tiene debajo, en su principio, en medio y al final. Si las tres caras miran
    igual (la marca va sobre algo plano), la marca recibe esa normal y se adelgaza al voltearse
    su cara. Las que van sobre algo curvo (un aro alrededor de un tubo) se dejan como estaban.
    Devuelve cuántas marcas recibieron normal."""
    import numpy as np
    from scipy.spatial import cKDTree
    cs, ns = [], []
    for v, f, _ in obj.formas:
        a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
        n = np.cross(b - a, c - a)
        l = np.linalg.norm(n, axis=1)
        ok = l > 1e-9
        cs.append(((a + b + c) / 3)[ok])
        ns.append(n[ok] / l[ok, None])
    C, N = np.vstack(cs), np.vstack(ns)
    arbol = cKDTree(C)
    nuevas, cuenta = [], 0
    for p, w, pu, n in obj.lineas:
        if n is None and len(p) >= 2:
            idx = [0, len(p) // 2, len(p) - 1]
            d, k = arbol.query(p[idx], k=6)
            elegidas = []
            for j in range(3):
                mejor = None
                for dd, kk in zip(d[j], k[j]):
                    s = float(np.dot(p[idx[j]] - C[kk], N[kk]))
                    if dd < lejos and .02 < abs(s) < pegada:
                        mejor = N[kk] * np.sign(s)
                        break
                elegidas.append(mejor)
            if all(e is not None for e in elegidas):
                e = np.array(elegidas)
                m = e.mean(0)
                if np.linalg.norm(m) > 1e-6:
                    m /= np.linalg.norm(m)
                    if (e @ m > acuerdo).all():
                        n = m
                        cuenta += 1
        nuevas.append((p, w, pu, n))
    obj.lineas = nuevas
    return cuenta


def original(carpeta, modulo, nombre=None):
    """Carga un módulo de la carpeta original con otro nombre (para usar sus funciones sin
    copiarlas cuando no cambian)."""
    nombre = nombre or f'orig_{modulo}'
    if nombre in sys.modules:
        return sys.modules[nombre]
    spec = importlib.util.spec_from_file_location(nombre, TRAZO / carpeta / f'{modulo}.py')
    m = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = m
    spec.loader.exec_module(m)
    return m
