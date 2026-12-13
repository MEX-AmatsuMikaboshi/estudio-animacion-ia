"""Plástico soplado, boca con pico para verter y asa de alambre abatida."""
from oficio import Dibujo,pieza,tubo,aro,np,pi,curva,cerrado
VISTAS=[(23,21),(-53,22),(28,49)]
def labio(p):
    x,y,z=np.moveaxis(p,-1,0)
    pico=np.exp(-(x/34)**2)*np.clip((y-225)/58,0,1)**2*(z<0)
    return np.stack([x,y+5*pico,z-29*pico],axis=-1)

def modelo():
    o=Dibujo()
    o.material='cuenco'
    perfil=[(0,114),(2,118),(10,118),(13,121),(25,123),(231,150),(260,153),
            (268,156),(268,160),(258,161),(258,165),(277,166),(282,164),(284,160),
            (284,154),(281,150),(271,149),(23,118),(13,112),(12,104)]
    o.torno(0,0,perfil,2.75,[(3,1.81),(10,2.01),(12,1.67),(14,2.26),(18,1.49)],
            n=192,transformar=labio)
    o.trazo(labio(aro((0,238,0),151.5,n=192)),1.72,.01)
    o.trazo(labio(aro((0,223,0),149.45,n=192)),1.38,.02)
    o.trazo(aro((0,12.5,0),89),1.4,.01)
    for k in (-1,1):
        o.caja((156*k,239,0),(14,41,42),6,2.37,0)
        pieza(o,(157*k,238,0),(k,0,0),[(0,14),(10,14),(12,9),(14,7)],2.38,[(1,1.6)])
    o.material='metal'
    a=np.linspace(-1,1,121)*pi/2
    caida=np.cos(a)
    p=np.c_[174*np.sin(a),238-99*caida,-147*caida]
    o.tubo(p,3.25,2.42,24,eje=(0,1,0))
    for k in [-1,1]:
        tubo(o,(163*k,238,0),(174*k,238,0),3.3,2.09)
    # Puño liso encajado en el tramo central del alambre.
    def mano(p):
        x,y,z=np.moveaxis(p,-1,0)
        v=np.sqrt(1-(x/174)**2)-1
        return np.stack([x,y-v*99,z-v*147],axis=-1)
    o.material="cuenco"
    pieza(o,(-49,139,-147),(1,0,0),[(0,9),(2,11),(7,11),(11,9),(87,9),(91,11),(96,11),(98,9)],
          2.49,[(2,1.43),(5,1.43)])
    p=o.formas[-1][0]
    p[:]=mano(p)
    for p,_,_,_ in o.lineas[-2:]:
        p[:]=mano(p)
    return o
