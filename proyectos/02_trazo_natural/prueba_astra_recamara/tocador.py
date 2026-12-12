"""Objetos de arreglo personal. El origen de cada modelo está sobre la cubierta."""
from tinta import Dibujo, np, aro, curva, pi


def perfume():
    o=Dibujo()
    o.material='vidrio'
    perfil=[(0,27),(3,33),(11,35),(19,38),(38,47),(53,48),(66,42),
            (78,26),(84,15),(87,13),(94,13)]
    o.torno(0,0,perfil,2.59,[(1,1.13),(2,1.62),(8,1.17)],suave=True)
    for a,h0,h1 in [(-2.38,14,61),(-2.18,27,67),(-.64,42,64),(.46,22,51)]:
        h=np.linspace(h0,h1,68)
        r=np.interp(h,*np.array(perfil).T)+.67
        o.trazo(np.c_[r*np.cos(a),h,r*np.sin(a)],1.48,.3)
    o.trazo(aro((0,37,0),47.7,'y',82,224,319),1.17,.24)
    o.material='madera'
    o.torno(0,0,[(85,16),(90,16),(94,12),(115,12),(121,8)],2.07,[(1,1.43),(2,1.38)])
    o.tubo(np.linspace((1,108,0),(24,108,0),7),6,1.79,eje=(0,1,0))
    o.tubo(curva([(-8,107,0),(-26,110,0),(-41,109,0),(-58,94,0)]),3.76,1.88,
           eje=(0,0,1))
    def pera(p):
        x,y,z=np.moveaxis(p,-1,0)
        return np.stack([-55-.48*y+.877*x,96-.877*y-.48*x,z],axis=-1)
    o.material='tela'
    o.torno(0,0,[(0,6),(7,9),(14,15),(26,21),(39,22),(50,18),(59,8),(61,5)],2.33,
            [(1,1.26),(6,1.29)],transformar=pera,suave=True)
    for t in (-2.26,-1.18):
        o.gesto(pera(np.array([[r*np.cos(t),y,r*np.sin(t)] for y,r in [(10,13),(25,22),(40,23),(57,12)]])),1.26)
    for dx in (-5,0,6):
        o.gesto([(-84+dx*.43,43,0),(-85+dx*.62,31,1),(-88+dx,8,2)],1.37,(0,.29))
    return o


def cepillo():
    o=Dibujo()
    # Lomo abombado con el mango ligeramente levantado por el cuello.
    o.torno(0,42,[(0,9),(2,29),(7,37),(14,39),(19,36),(21,30)],2.22,[(3,1.34)],
            transformar=lambda p:p*[1,1,1.53]+[0,0,-22.26])
    t=np.linspace(0,1,55)
    o.tubo(np.c_[0*t,16+2*np.sin(t*pi),-7-111*t],np.interp(t,[0,.23,.5,.91,.98,1],[14,11,10,14,9,2]),
           2.39,28,eje=(1,0,0))
    o.trazo(aro((0,24,-101),4.1,'y',40),1.48,0)
    o.torno(0,42,[(18.4,31),(24,27),(27,19),(28,6)],1.84,[(1,1.12)],
            transformar=lambda p:p*[1,1,1.57]+[0,0,-23.94])
    for i in range(-1,2):
        for j in range(-3,4):
            if (i/2.27)**2+(j/3.35)**2>1: continue
            x,z=i*16,j*13+(i%2)*6
            alto=48-.005*x*x-.003*z*z
            o.trazo([(x,22,z+42),(x*1.21,alto,z*1.12+42)],1.63,.06)
    return o
