"""Tres vistas de un mueble con el mismo modelo.

Uso, desde la raíz del estudio:
  python -I proyectos/02_trazo_natural/prueba_claude_sala/vistas.py sofa 2
deja sofa/versiones/v2_01_ojos.png, v2_02_tres_cuartos.png y v2_03_arriba.png.
Con --final las copia además como las vistas vigentes de la carpeta del mueble.
"""
import sys
import json
import argparse
from pathlib import Path
AQUI=Path(__file__).resolve().parent
sys.path.insert(0,str(AQUI))
sys.dont_write_bytecode=True
from nucleo import fijar

VISTAS=('01_ojos','02_tres_cuartos','03_arriba')
# Giro y elevación en grados; el frente de cada mueble mira hacia -Z.
# La primera se ajusta para que el ojo quede a 1.45 m del piso.
TOMAS={'sofa':[(-27,None),(36,23),(-16,52)],
       'mesa_centro':[(-30,None),(38,26),(-14,58)],
       'mueble_tv':[(-24,None),(40,18),(-20,50)],
       'planta':[(-20,None),(42,14),(-30,48)],
       # Encargo 36: la cocina.
       'estufa':[(25,None),(-38,20),(20,52)],
       'mueble_tarja':[(-24,None),(36,22),(-14,55)],
       'alacena':[(-22,None),(34,8),(-18,-20)],
       'garrafon':[(-30,None),(48,18),(-20,55)],
       'mesa_cocina':[(-28,None),(40,20),(-15,58)]}
# El ángulo del catálogo y del encargo 34 para la lámina de antes y después de la estufa.
ESTUFA_CATALOGO=(25,14)
OJO=1450.

def fabrica(nombre):
    if nombre=='sofa':
        from sofa import sofa
        return sofa
    if nombre=='mesa_centro':
        from mesa import mesa_centro
        return mesa_centro
    if nombre=='mueble_tv':
        from mueble_tv import mueble_tv
        return mueble_tv
    if nombre=='planta':
        from planta import planta
        return planta
    if nombre=='estufa':
        from estufa import estufa
        return estufa
    if nombre=='mueble_tarja':
        from tarja import mueble_tarja
        return mueble_tarja
    if nombre=='alacena':
        from tarja import alacena
        return alacena
    if nombre=='garrafon':
        from garrafon import garrafon
        return garrafon
    if nombre=='mesa_cocina':
        from mesa_cocina import mesa_cocina
        return mesa_cocina
    raise KeyError(nombre)

def tomas(o,nombre):
    from tinta import np
    piv,radio=o.limites()
    dist=4.4*radio
    res=[]
    for a,b in TOMAS[nombre]:
        if b is None:
            b=float(np.degrees(np.arcsin((OJO-piv[1])/dist)))
        res.append((a,round(b,3)))
    return res

def hacer(nombre,v,final=False,cuales=(0,1,2)):
    from tinta import dibujar
    o=fabrica(nombre)(v)
    carpeta=AQUI/nombre
    (carpeta/'versiones').mkdir(parents=True,exist_ok=True)
    fichas=[]
    for i,ang in enumerate(tomas(o,nombre)):
        if i not in cuales:
            continue
        im,ficha=dibujar(o,ang,lado=1610)
        ruta=carpeta/'versiones'/f'v{v}_{VISTAS[i]}.png'
        im.save(ruta)
        if final:
            im.save(carpeta/f'{VISTAS[i]}.png')
        fichas.append(dict(ficha,vista=VISTAS[i],version=v))
        print(ruta.relative_to(AQUI),ficha['ojo_mm'],flush=True)
    return fichas

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('nombre')
    p.add_argument('version',type=int)
    p.add_argument('--final',action='store_true')
    p.add_argument('--solo',type=int,nargs='*',default=[0,1,2])
    p.add_argument('--nucleo',type=int,default=0)
    a=p.parse_args()
    fijar(a.nucleo)
    hacer(a.nombre,a.version,a.final,a.solo)
