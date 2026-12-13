"""python -B estudio.py cuarto1 (o añadir --elegir para buscar encuadres)."""
from pruebas import *
from escena import montar,muebles,toma
def opciones(o,d):
    hoja=Image.new('L',(1728,486*4),255)
    for j,(a,b,x,y,z,l,f) in enumerate([
          (14,6,0,1070,-719,4090,1555),(-16,18,0,1050,-680,4110,1520),
          (21,9,-30,1042,-820,4440,1750),(-10,12,-70,1033,-790,3930,1598),
          (12,13,-95,1050,-572,3690,1450),(-22,25,-110,1006,-950,4590,1700),
          (7,6,-64,1074,-811,3820,1580),(-18,9,0,1103,-654,3850,1527)]):
        im,_=dibujar(o,(a,b),tam=(864,486),centro=(x,y,z),dist=l,foco=f*.45,grosor=.59,ss=2)
        hoja.paste(im,(j%2*864,j//2*486))
    guardar(hoja,d/'camaras.png')
if __name__=='__main__':
    base=Path(__file__).resolve().parent
    d=base/'proceso'/sys.argv[1]
    assert d.resolve().is_relative_to(base)
    d.mkdir(exist_ok=False)
    for f in ['escena.py','cuarto.py']:
        shutil.copyfile(base/f,d/f)
    o=montar(muebles())
    if '--elegir' in sys.argv:
        opciones(o,d)
    else:
        for i in [0,1]:
            guardar(toma(o,i)[0],d/f'lavanderia_{i+1}.png')
