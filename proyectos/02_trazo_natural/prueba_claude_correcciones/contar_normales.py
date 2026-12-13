"""Encargo 45, comprobación de la regla 24: cuántas marcas traen normal antes y después.
Cada objeto y cada lado en su propio proceso (las plumas se llaman igual).
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_claude_correcciones/contar_normales.py ropero librero alacena lavabo_r24"""
import sys
import subprocess
import importlib
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path(__file__).resolve().parent))
from generar import entrada, TRAZO

if len(sys.argv) > 2 and sys.argv[1] == '--uno':
    nombre, lado = sys.argv[2], sys.argv[3]
    e = entrada(nombre, lado)
    sys.path.insert(0, str(TRAZO / e['carpeta']))
    m = importlib.import_module(e['modulo'])
    o = getattr(m, e['funcion'])(*e.get('args', []))
    con = sum(n is not None for _, _, _, n in o.lineas)
    print(f'{nombre:12s} {lado:8s} marcas: {len(o.lineas):4d}  con normal: {con:4d} ({100 * con / max(1, len(o.lineas)):.0f} %)')
else:
    for nombre in sys.argv[1:]:
        for lado in ('antes', 'despues'):
            subprocess.run([sys.executable, '-I', '-B', '-X', 'utf8', __file__, '--uno', nombre, lado])
