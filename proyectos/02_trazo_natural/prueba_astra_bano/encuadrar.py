"""Comparar posibles tomas sin cambiar el montaje."""
from generar import Image,Path,sys
from escena import montar,muebles,dibujar
from revision import guardar
opciones=[
 (17,6,80,1010,3050,1190,(-22,0)),
 (-7,24,-70,1060,3110,1170,(55,-12)),
 (19,5,0,1020,2600,1000,(0,0)),
 (-11,16,-130,1040,2590,942,(54,-12)),
 (13,9,60,1020,2380,895,(-58,0)),
 (-14,8,-172,1020,2340,873,(70,0)),
 (18,8,72,1020,3340,1300,(-53,0)),
 (-25,30,-125,1030,3450,1250,(60,-37))]
def camara(a,b,x,y,d,f,v):
    return dict(ang=(a,b),centro=(x,y,-560),dist=d,foco=f,despl=v,grosor=.94)
if __name__=='__main__':
    d=Path('proceso')/sys.argv[1]
    d.mkdir()
    p=montar(muebles())
    h=Image.new('L',(1536,432*4),255)
    for j,k in enumerate(opciones):
        kw=camara(*k)
        kw['foco']*=.4
        kw['despl']=[.4*u for u in kw['despl']]
        kw['grosor']=.54
        im,info=dibujar(p[0],tam=(768,432),reflejo=p[1],ss=2,**kw)
        guardar(im,d/f'{j}.png')
        h.paste(im,(j%2*768,j//2*432))
        print(j,info['ojo_mm'])
    guardar(h,d/'seleccion.png')
