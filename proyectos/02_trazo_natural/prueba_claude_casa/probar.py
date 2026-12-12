"""Prueba rápida de una toma o de un mueble, para las pasadas de revisión.

  python -I proyectos/02_trazo_natural/prueba_claude_casa/probar.py sala sala_2 salida.png
  python -I proyectos/02_trazo_natural/prueba_claude_casa/probar.py mueble estufa salida_prefijo
"""
import sys
from pathlib import Path
AQUI=Path(__file__).resolve().parent
sys.path.insert(0,str(AQUI))
sys.dont_write_bytecode=True
from nucleo import fijar

if __name__=='__main__':
    tipo,nombre,salida=sys.argv[1:4]
    fijar(int(sys.argv[4]) if len(sys.argv)>4 else 0)
    if tipo=='sala':
        from cuarto import sala,toma
        im,info=toma(sala(3),nombre)
        im.save(salida)
        print(info)
    elif tipo=='cocina':
        from cocina import cocina,toma
        im,info=toma(cocina(),nombre)
        im.save(salida)
        print(info)
    else:
        import vistas
        from tinta import dibujar
        o=vistas.fabrica(nombre)(3)
        for i,ang in enumerate(vistas.tomas(o,nombre)):
            im,ficha=dibujar(o,ang,lado=1610)
            im.save(f'{salida}_{vistas.VISTAS[i]}.png')
            print(vistas.VISTAS[i],ficha['ojo_mm'])
