"""Guarda una nueva tanda sin escribir sobre las que ya existen."""
from generar import Path, sys, dibujar
from escena import montar, toma, muebles, VISTAS
from revision import guardar,lamina
d=Path('proceso')/sys.argv[1]
d.mkdir(exist_ok=True,parents=True)
m=muebles()
esc=montar(m)
for i in [0,1]:
    im,info=toma(esc,i)
    guardar(im,d/f'bano_{i+1}.png')
    print(info,flush=True)
if 'objetos' in sys.argv:
    for n,angulos in VISTAS.items():
        (d/n).mkdir()
        for j,ang in enumerate(angulos,1):
            guardar(dibujar(m[n],ang)[0],d/n/f'{j}.png')
        print(n,flush=True)
    lamina(d,VISTAS,d/'conjunto.png')
