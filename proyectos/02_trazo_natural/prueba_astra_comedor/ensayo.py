"""python -B ensayo.py nombre_de_la_pasada"""
import cpu,sys,shutil
from pathlib import Path
from pruebas import guardar
from escena import *
base=Path(__file__).resolve().parent
destino=base/'proceso'/sys.argv[1]/'comedor'
assert destino.resolve().is_relative_to(base/'proceso')
destino.mkdir(exist_ok=False,parents=True)
for n in ('escena','casa','cuarto','cristal','tinta'):
    shutil.copyfile(base/(n+'.py'),destino/(n+'.py'))
o=montar(muebles())
for i in range(2):
    im,info=toma(o,i)
    print(info,flush=True)
    guardar(im,destino/f'{i+1}.png')
    guardar(im.resize((480,270),3),destino/f'lectura_{i+1}.png')
