"""Prueba de trabajo de las dos tomas del cuarto: deja proceso/sala_N_vK.png.
python -I proyectos/02_trazo_natural/prueba_claude_sala/probar_sala.py K [1|2]"""
import sys
from pathlib import Path
AQUI=Path(__file__).resolve().parent
sys.path.insert(0,str(AQUI))
sys.dont_write_bytecode=True
from nucleo import fijar
fijar(int(sys.argv[3]) if len(sys.argv)>3 else 0)
from cuarto import sala, toma
k=sys.argv[1]
cuales=sys.argv[2].split(',') if len(sys.argv)>2 else ['1','2']
o=sala(3)
(AQUI/'proceso').mkdir(exist_ok=True)
for n in cuales:
    im,info=toma(o,'sala_'+n)
    im.save(AQUI/'proceso'/f'sala_{n}_v{k}.png')
    print('sala',n,info,flush=True)
