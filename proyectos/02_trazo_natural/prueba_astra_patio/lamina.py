"""Desde la carpeta del patio, python -B lamina.py otra_revision"""
import sys
import cpu
from PIL import Image, ImageDraw, ImageFont, ImageChops
from generar import BASE,NOMBRES,MODULOS,SALAS,guardar
from control import medir,obstaculos
from escena import muebles, patio

def plano(m):
    datos=medir(m)
    limites=obstaculos(m)
    im=Image.new('L',(1480,1860),255)
    t=ImageDraw.Draw(im)
    def rotulo(x,y,s,n=25,f='segoeui',a='lm'):
        t.text((x,y),s,fill=0,font=ImageFont.truetype(f+'.ttf',n),anchor=a)
    def pp(x,z):
        return (round(515+.18*x),round(421-.18*z))
    def linea(a,w=2):
        t.line([pp(x,z) for x,z in a],0,w,joint='curve')
    def punto(c,r):
        x,y=pp(*c)
        t.ellipse((x-r,y-r,x+r,y+r),outline=0,width=2)
    rotulo(68,65,'El paso por el patio',52,'georgia')
    rotulo(1412,77,'VISTA EN PLANTA     /     Medidas del dibujo',23,a='rm')
    t.line((68,123,1412,123),fill=0,width=2)
    for n,p in limites.items():
        if n.startswith('puerta '):
            linea([*p,p[0]],2)
        else:
            linea([*p,p[0]],3)
    e=patio.ENTRADA
    linea([(e-685,0),(e-685,-582),(e+685,-582),(e+685,0)],2)
    for n,s in [('hule','Hule'),('nopal','Nopal'),('mesa','Mesa'),('silla','Silla'),('patin','Patín'),('bote','Bote'),('cinta','Lata'),('manguera','Manguera')]:
        c=limites[n]
        x,y=pp(*((c.min(0)+c.max(0))/2))
        if n=='cinta':
            x+=7
        rotulo(x,y,s,20,a='mm')
    rotulo(*pp(1160,637),'Casa',33,'georgia','mm')
    rotulo(*pp(484,-7540),'Reja',32,'georgia','mm')
    for i,(n,v) in enumerate(datos['recorridos'].items(),1):
        camino=v['centro_xz_mm']
        linea(camino,4)
        c=camino[len(camino)//2] if n=='entrada' else camino[-1]
        punto(c,54)
        x,y=pp(*c)
        t.ellipse((x-17,y-17,x+17,y+17),fill=255,outline=0,width=2)
        rotulo(x,y,str(i),21,'segoeuib','mm')
    rotulo(1012,218,'Disco de 60 cm',34,'georgia')
    for y,s in enumerate(['Cada círculo tiene el mismo','diámetro. El trazo pasa por','el centro del recorrido.']):
        rotulo(1012,276+y*36,s)
    rotulo(1012,466,'Radio libre mínimo',31,'georgia')
    rotulo(1012,513,'Cota conservadora en cm',23)
    for i,(n,v) in enumerate(datos['recorridos'].items(),1):
        y=533+68*i
        rotulo(1012,y,str(i)+'   '+n.capitalize(),26,'segoeuib')
        rotulo(1402,y,('%.2f'%(v['radio_libre_conservador_mm']/10)).replace('.',','),26,a='rm')
        t.line((1012,y+34,1402,y+34),fill=0,width=1)
    rotulo(1012,1010,'Qué se midió',32,'georgia')
    for y,s in enumerate(['Se rodeó cada pieza por','fuera, incluidas las hojas.','La puerta se midió por partes','para contar el espacio que','ocupa la manija.','','El disco sube el escalón,','pasa sobre el tapete y evita','el avión de papel del piso.','','Los polígonos son límites','de la prueba de paso.']):
        rotulo(1012,1070+y*36,s,24)
    t.line((1012,1640,1192,1640),fill=0,width=4)
    for x in [1012,1192]:
        t.line((x,1631,x,1649),fill=0,width=3)
    rotulo(1213,1640,'1 metro',24)
    return im

def lamina(carpeta):
    d=BASE/'proceso'/carpeta
    if not d.resolve().is_relative_to(BASE/'proceso'):
        raise ValueError(carpeta)
    d.mkdir(exist_ok=False)
    res=Image.Resampling.LANCZOS
    hoja=Image.new('L',(480,560),255)
    for i,n in enumerate(SALAS):
        with Image.open(BASE/n) as img:
            hoja.paste(img.resize((480,270),res),(0,i*290))
    guardar(hoja,d/'lectura.png')
    for mitad in range(2):
        panel=Image.new('L',(1530,2000),255)
        for j,mod in enumerate(MODULOS[mitad*5:mitad*5+5]):
            for i,f in enumerate(NOMBRES):
                with Image.open(BASE/mod.__name__/f) as im:
                    x,y,r,b=ImageChops.invert(im).getbbox()
                    p=im.crop((x-6,y-6,r+6,b+6))
                    p.thumbnail((480,370),res)
                    panel.paste(p,(255+510*i-p.width//2,200+400*j-p.height//2))
        guardar(panel,d/f'angulos_{mitad+1}.png')
    for path,nota,caja,factor in [
        ('puerta/01_frente','chapa',(788,711,1218,1109),1.5),
        ('puerta/02_costado','bisagras',(713,142,1230,1710),1),
        ('macetas/01_frente','nervios',(425,29,1462,1050),1),
        ('cinta/01_frente','hijuelo',(17,502,983,1299),1),
        ('nopal/03_arriba','flor',(52,200,954,956),1),
        ('manguera/01_frente','llave',(338,16,902,527),1.5),
        ('manguera/03_arriba','vueltas',(19,319,1875,1664),1),
        ('mesa/01_frente','faldon',(48,57,1755,758),1),
        ('silla/02_costado','perno',(300,440,1310,1620),1),
        ('tapete/01_frente','orilla',(468,720,1468,1190),1),
        ('bote/02_costado','bolsa',(125,55,1576,859),1),
        ('patio_1','entrada',(352,77,1219,821),1.45),
        ('patio_1','riego',(0,571,665,1060),1.68),
        ('patio_2','mesa',(114,487,833,1002),1.65),
        ('patio_2','calle',(780,180,1400,642),1.8)]:
        with Image.open(BASE/(path+'.png')) as im:
            p=im.crop(caja)
            guardar(p.resize(tuple(round(a*factor) for a in p.size),res),d/(nota+'.png'))
    guardar(plano(muebles()),d/'paso.png')
if __name__=='__main__':
    lamina(sys.argv[1] if len(sys.argv)>1 else 'cierre')
