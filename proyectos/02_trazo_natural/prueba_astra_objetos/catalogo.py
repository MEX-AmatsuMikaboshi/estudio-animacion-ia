"""El antes se calcula en memoria con el director del estudio y el guion intacto."""
from pathlib import Path
import os
import json
import sys
from PIL import Image, ImageChops

BASE = Path(__file__).resolve().parent
ORIGEN = BASE.parent / 'catalogo_objetos'
# Azimut y elevación en grados. En ambos dibujos el frente mira hacia -Z.
TOMAS = {'cama': [(-43,9), (32,19), (-26,56)],
         'buro': [(-36,40), (32,17), (24,63)],
         'silla': [(32,24), (-49,12), (-27,56)],
         'refrigerador': [(-29,8), (42,16), (-33,52)]}
VISTAS = ('01_ojos','02_tres_cuartos','03_arriba')

def recorte(im):
    return ImageChops.invert(im.convert('L')).point(lambda x: 255 if x>35 else 0).getbbox()

def antes(destino, nombres):
    sys.path.insert(0,str(ORIGEN))
    import generar as original
    os.environ['CUDA_VISIBLE_DEVICES']='-1'
    original.torch.set_num_threads(1)
    original.torch.set_num_interop_threads(1)
    original.v.LADO = 2100
    for nombre in nombres:
        carpeta = destino/nombre/'catalogo'
        carpeta.mkdir(parents=True,exist_ok=True)
        vistas=original.Vistas(json.loads((ORIGEN/nombre/'guion.json').read_text(encoding='utf8')))
        for vista,ang in zip(VISTAS,TOMAS[nombre]):
            ruta=carpeta/(vista+'.png')
            if ruta.exists():
                raise FileExistsError(ruta)
            im=vistas.tomar(*ang)[0].convert('L')
            print(nombre,vista,im.size,recorte(im),flush=True)
            im.save(ruta)
