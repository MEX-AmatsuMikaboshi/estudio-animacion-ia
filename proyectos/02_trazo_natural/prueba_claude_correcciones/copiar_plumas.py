"""Encargo 45: copia a esta carpeta las plumas de Astra que necesitan la regla 24 y les cambia
solo el corte de las marcas con normal (RECETA_8.md): en vez de apagarse de golpe cuando el
coseno baja de 0.045, se adelgazan con u²(3 − 2u), u = coseno / 0.36.

python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/copiar_plumas.py
Las originales solo se leen."""
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TRAZO = AQUI.parent
ANTES = """        if n is not None:
            d=ojo-p.mean(0)
            if np.dot(d,n)/np.linalg.norm(d)/np.linalg.norm(n)<.045:
                continue
"""
DESPUES = """        if n is not None:
            d=ojo-p.mean(0)
            # 45: regla 24 (RECETA_8.md). Antes: se apagaba de golpe bajo 0.045.
            inc=np.dot(d,n)/np.linalg.norm(d)/np.linalg.norm(n)
            if inc<=0:
                continue
            f=min(1.,inc/.36)
            t=t*f*f*(3-2*f)
"""
COPIAS = {'tinta_bano45.py': 'prueba_astra_bano/tinta.py',
          'tinta_recamara45.py': 'prueba_astra_recamara/tinta.py'}

for destino, origen in COPIAS.items():
    texto = (TRAZO / origen).read_text(encoding='utf8')
    assert texto.count(ANTES) == 1, (origen, texto.count(ANTES))
    texto = texto.replace(ANTES, DESPUES)
    cabeza = (f'# Encargo 45: copia de {origen} (Astra 6.3). Único cambio: regla 24, marcado «45».\n')
    (AQUI / destino).write_text(cabeza + texto, encoding='utf8')
    print(destino, '<-', origen)
