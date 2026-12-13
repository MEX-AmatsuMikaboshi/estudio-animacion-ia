"""Prueba rápida de un modelo: dibuja un objeto o una toma y la guarda en revision/.

  python -I proyectos/02_trazo_natural/prueba_claude_cuarto/mirar.py modulo funcion giro elevacion nombre
  python -I proyectos/02_trazo_natural/prueba_claude_cuarto/mirar.py toma cocina cocina_1 nombre
"""
import sys, time, importlib
from pathlib import Path
AQUI=Path(__file__).resolve().parent
sys.path.insert(0,str(AQUI))
sys.dont_write_bytecode=True
from nucleo import fijar
fijar(0)
t0=time.time()
if sys.argv[1]=='toma':
    m=importlib.import_module(sys.argv[2])
    o=getattr(m,m.MODELO)(3)
    im,info=m.toma(o,sys.argv[3])
    nombre=sys.argv[4]
else:
    from tinta import dibujar
    m=importlib.import_module(sys.argv[1])
    o=getattr(m,sys.argv[2])(3)
    im,info=dibujar(o,(float(sys.argv[3]),float(sys.argv[4])),lado=1610)
    nombre=sys.argv[5]
(AQUI/'revision').mkdir(exist_ok=True)
im.save(AQUI/'revision'/f'{nombre}.png')
print(nombre,round(time.time()-t0,1),'s',info.get('ojo_mm'))
