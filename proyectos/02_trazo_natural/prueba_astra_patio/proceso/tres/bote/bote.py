"""Cuerpo del bote a partir de su ficha, asas huecas, bolsa y tapa."""
from taller import *
import json
from pathlib import Path
P=json.loads((Path(__file__).resolve().parent.parent/'catalogo_objetos/bote_basura/guion.json').read_text(encoding='utf8'))['parametros']
VISTAS=((16,21),(-64,29),(162,43))
def modelo():
    o=Dibujo()
    h=P['alto']
    a=P['diametro_base']/2
    b=P['diametro_boca']/2
    d=P['diametro_tapa']/2
    r=P['ancho_con_asas']/2
    t=P['alto_tapa']
    o.torno(0,0,[(0,a-7),(5,a),(23,a),(29,a-3),(41,a-2),(462,b-18),(471,b-16),
                 (473,b-9),(483,b-9),(486,b-16),(h-28,b-14),(h-19,b-8),(h-10,b-7),(h,b)],2.7,[(3,1.62),(7,1.62),(9,1.4)],n=128,suave=True)
    for s in (-1,1):
        p=np.array([(212,75),(r-33,75),(r-19,70),(r-12,58),(r-12,-58),(r-19,-70),(r-33,-75),(212,-75)])
        o.tubo(curva([(s*x,500,z) for x,z in p]),11.5,2.44,eje=Y)
        for l in [-1,1]:
            o.caja((s*224,493,l*75),(24,43,32),5,2.21,1.49)
    o.material='tela'
    a=np.arange(400)*2*pi/400
    u=np.linspace(0,1,19)[:,None]
    caida=38+5*np.sin(a*4)+3*np.sin(a*17)+37*np.exp(-((a-4.4)/.22)**2)+18*np.exp(-((a-1.1)/.38)**2)
    altura=h-u*caida
    radio=b-6+6*np.sin(u*pi*.7)+(3+5*np.sin(a*15+u*.51)+3*np.sin(a*33+2*u))*u
    p=np.stack([radio*np.cos(a),altura,radio*np.sin(a)],axis=-1)
    o.superficie(p,2.16,True)
    for i in (9,44,52,98,135,147,193,207,249,267,283,319,358,388):
        j=np.arange(5+i%7,19)
        v=np.array([np.cos(a[i]),0,np.sin(a[i])])
        s=j-j[0]
        q=p[j,i]+(s*(1 if i%3 else -1)*.93)[:,None]*np.cross(v,Y)
        o.gesto(q+2.2*v,1.51,(.57,.05),v)
    o.material='madera'
    o.torno(0,0,[(h-13,d-3),(h-9,d),(h+8,d),(h+13,d-4),(h+t-4,213),(h+t,207),
                      (h+t,191),(h+t-9,177),(h+t-9,149),(h+t-2,136),(h+t-2,42),(h+t-2,0)],
            2.6,[(2,1.84),(5,1.61),(7,1.42),(9,1.27)],n=128,suave=True)
    p=[(-65,-4),(-65,31),(-59,44),(-38,48),(38,48),(59,44),(65,31),(65,-4)]
    o.tubo(curva([(x,h+t+y,0) for x,y in p],98),12,2.4,eje=Z)
    for s in [-1,1]:
        o.caja((s*65,h+t,0),(38,10,44),9,2.1,1.22)
    return o
