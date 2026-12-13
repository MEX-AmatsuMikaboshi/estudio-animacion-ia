"""Comprobación a escala en planta. python -B planta.py cierre"""
import cpu
import sys,json
from PIL import Image,ImageDraw,ImageFont
from generar import BASE,guardar

def comprobar_paso(destino):
    d=BASE/'proceso'/destino
    if not d.resolve().is_relative_to(BASE/'proceso'):
        raise ValueError(destino)
    datos=json.loads((BASE/'camaras.json').read_text(encoding='utf8'))['medidas']
    info=datos['paso']
    res=2
    im=Image.new('L',(2120*res,1230*res),255)
    lapiz=ImageDraw.Draw(im)
    def texto(x,y,t,n=25,font='segoeui',pos='mm'):
        lapiz.text((round(x*res),round(y*res)),t,0,font=ImageFont.truetype(font+'.ttf',n*res),anchor=pos)
    texto(72,75,'El paso en el comedor',54,'georgia','lm')
    texto(2048,76,'VISTA DESDE ARRIBA     /     4.32 × 3.54 m',26,pos='rm')
    lapiz.line([144,264,4096,264],0,5)
    for i in [0,1]:
        centro=550+1020*i
        def plano(x,z):
            return (round((centro+.208*x)*res),round((282-.208*z)*res))
        def caja(x,z,r,t,w=3):
            lapiz.rectangle([plano(x,t),plano(r,z)],outline=0,width=w*res)
        def ruta(puntos,w=2):
            lapiz.line([plano(*p) for p in puntos],0,w*res,joint='curve')
        def circulo(x,z):
            lapiz.ellipse([plano(x-300,z+300),plano(x+300,z-300)],outline=0,width=res*3)
        texto(centro-450,201,['01    Desde el frente abierto','02    Con la silla retirada'][i],34,'segoeuib','lm')
        ruta([(-2160,-3540),(-2160,0),(2160,0),(2160,-3540)],4)
        caja(-1993,-211,-567,0,2)
        texto(*[n/res for n in plano(-1280,-102)],'Ventana',20)
        for nombre,(a,b) in datos['limites_mm'].items():
            if a[1]>0:continue
            dx=i*info['retiro_mm'] if nombre=='silla3' else 0
            caja(a[0]+dx,a[2],b[0]+dx,b[2],3 if nombre in ('mesa','vitrina') else 2)
            u,v=plano((a[0]+b[0])/2+dx,(a[2]+b[2])/2)
            texto(u/res,v/res-(16 if nombre in ('silla','silla1') else 0),dict(vitrina='Trastero',mesa='Mesa y mantel').get(nombre,'Silla'),22)
        if not i:
            for k,valor in info['rutas'].items():
                if k=='entrar_al_asiento':continue
                puntos=valor['tramos_xz_mm']
                ruta(puntos)
                circulo(*puntos[-1])
        else:
            puntos=info['rutas']['entrar_al_asiento']['tramos_xz_mm']
            ruta(puntos)
            circulo(*puntos[-1])
            x,z=puntos[-1]
            inicio=datos['limites_mm']['mesa'][1][0]
            fin=inicio+info['hueco_al_retirar_mm']
            u,v=plano((inicio+fin)/2,z+472)
            texto(u/res,v/res,'64 cm',23,'segoeuib')
            ruta([(inicio,z+359),(fin,z+359)])
            for u in [inicio,fin]:
                ruta([(u,z+316),(u,z+402)])
            circulo(0,-3180)
        texto(centro,1040,'Entrada',22)
    texto(74,1117,'Cada círculo mide 60 cm de diámetro. Las cajas incluyen las puntas del mantel y los respaldos.',29,pos='lm')
    texto(74,1172,'Al mover 62 cm la silla derecha queda sitio para entrar de frente. Las líneas muestran el recorrido del centro del círculo.',26,pos='lm')
    guardar(im.resize((2120,1230),Image.Resampling.LANCZOS),d/'planta.png')
if __name__=='__main__': comprobar_paso(sys.argv[1])
