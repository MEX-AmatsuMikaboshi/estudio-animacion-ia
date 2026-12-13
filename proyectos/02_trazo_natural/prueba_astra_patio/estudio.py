"""Guardar cada prueba de cámara en una carpeta nueva."""
import cpu
from pathlib import Path
import sys,shutil,json
from pruebas import guardar
from escena import *
from PIL import Image
if __name__=='__main__':
    base=Path(__file__).resolve().parent
    destino=base/'proceso'/sys.argv[1]
    if not destino.resolve().is_relative_to(base/'proceso'):
        raise ValueError(destino)
    destino.mkdir(exist_ok=False)
    for f in ['escena','patio','familia','barrio']:
        if (base/(f+'.py')).exists():
            shutil.copyfile(base/(f+'.py'),destino/(f+'.py'))
    o=montar(muebles())
    for k in (0,1):
        im,info=toma(o,k)
        print(info,flush=True)
        guardar(im,destino/f'patio_{k+1}.png')
        guardar(im.resize((480,270),Image.Resampling.LANCZOS),destino/f'chico_{k+1}.png')
