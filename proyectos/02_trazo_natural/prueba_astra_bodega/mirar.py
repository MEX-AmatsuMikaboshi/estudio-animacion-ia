"""python -B mirar.py nombre_de_la_pasada"""
import cpu
import sys, shutil
from pathlib import Path
from pruebas import guardar
from escena import muebles,montar,toma
from PIL import Image
base=Path(__file__).resolve().parent
d=base/'proceso'/sys.argv[1]
assert d.resolve().is_relative_to(base)
d.mkdir(parents=True,exist_ok=False)
for f in ['escena.py','familia.py','cuarto.py']:
    shutil.copyfile(base/f,d/f)
o=montar(muebles())
for i in range(2):
    im,info=toma(o,i)
    guardar(im,d/f'bodega_{i+1}.png')
    guardar(im.resize((480,270),Image.Resampling.LANCZOS),d/f'lectura_{i+1}.png')
    print(info,flush=True)
