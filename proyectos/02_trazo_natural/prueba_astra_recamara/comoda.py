"""Cómoda, espejo oval sobre pivotes y objetos que se pueden retirar."""
from carpinteria import estructura, cajon
from tinta import Dibujo, np, aro, curva, pi
from recamara import veta
from tocador import perfume, cepillo

TAPA=881.25
CENTRO=1412.
VIDRIO=129.


def espejo(o):
    # Eje y pies torneados. El marco tiene un escalón a cada lado del vidrio.
    for k in (-1,1):
        x=414*k
        o.caja((x,TAPA+12,145),(102,24,148),14,2.36,1.45,bisel=7)
        o.caja((x,TAPA+40,145),(73,35,88),9,2.28,1.19)
        perfil=[(TAPA+56,33),(949,35),(956,33),(961,24),(990,20),
                (1022,26),(1057,22),(1272,18),(1300,23),(1305,26),
                (1313,25),(1317,19),(1394,19),(1400,25),(1410,25),(1416,19),
                (1464,16),(1474,20),(1483,18),(1486,12),(1491,17),(1504,24),(1518,23),(1532,14),(1536,9),(1538,1.8)]
        o.torno(x,145,[(y+(55 if y>1200 else 0),r) for y,r in perfil],
                2.64,[(2,1.25),(6,1.26),(9,1.33),(14,1.32),(18,1.52)],suave=True)
        def eje(p):
            return np.stack([k*p[...,1],CENTRO+p[...,0],145+p[...,2]],axis=-1)
        o.torno(0,0,[(349,13),(368,13),(373,16),(379,16),(385,9),(438,9),
                 (442,15),(451,16),(459,11)],2.17,[(3,1.27),(6,1.35)],transformar=eje)
        o.gesto([(x-8,1075,124),(x-7,1156,126),(x-8,1250,128)],1.3,.32)
    t=np.linspace(0,2*pi,208,endpoint=False)
    def oval(rx,z,t=t):
        return np.stack([rx*np.cos(t),CENTRO+(rx+60)*np.sin(t),z+0*t],axis=-1)
    marco=[oval(r,z) for r,z in [(316,168),(349,168),(360,161),(363,147),
                (361,128),(357,117),(351,112),(344,111),(324,113),(319,117),(316,125),(316,168)]]
    o.superficie(marco,2.96,True)
    for i,w in [(5,1.47),(8,1.71),(9,1.16)]:
        o.trazo(np.vstack([marco[i],marco[i][0]]),w,0)
    for a,b in ((.18,1.32),(1.8,2.6),(3.42,4.58),(5.2,5.69)):
        o.trazo(oval(341,110,np.linspace(a,b,95)),1.41,.24)
    o.material='espejo'
    o.superficie([oval(318,VIDRIO),oval(318,154)],1.68,True,True)
    o.material='vidrio'
    for x,h,l in ((-91,206,114),(-59,214,54),(210,12,77),(237,14,41)):
        o.trazo([(x,CENTRO+h,VIDRIO-.6),(x+l*.78,CENTRO+h+l,VIDRIO-.6)],1.47,.36)
    o.material='madera'


def comoda(vestida=True,abrir=64):
    o=Dibujo()
    estructura(o,1118,472,828)
    # Las divisiones horizontales reciben frentes de altura decreciente.
    o.caja((0,478,-91),(1006,652,166),4,1.55,0)
    for y in (346,526,691):
        o.caja((0,y,-214),(1006,18,42),4,2.12,1.16)
    for i,(y,h) in enumerate(((242,182),(437,156),(609,139))):
        cajon(o,0,y,-248-(0,3,1)[i],991,h,semilla=i+1)
    o.caja((0,753,-218),(27,116,35),4,2.31,1.34)
    for k in (-1,1):
        cajon(o,k*256,752,-248,477,99,abrir if k==-1 else 0,semilla=(2 if k<0 else 0))
    veta(o,(-477,TAPA+.16,-186),(1,0,0),(0,0,1),302,2.3,1.23)
    veta(o,(294,TAPA+.16,22),(1,0,0),(0,0,1),113,1.2,1.16)
    espejo(o)
    if vestida:
        o.juntar(perfume(),(-112,TAPA,-58),-12)
        o.juntar(cepillo(),(117,TAPA,-189),76)
    return o
