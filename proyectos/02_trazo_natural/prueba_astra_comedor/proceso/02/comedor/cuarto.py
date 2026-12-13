"""Comedor abierto hacia el espectador. Eje Y vertical, milímetros."""
from taller import *
import casa
M,FONDO=2160,3540
VENTANA=-1050
def piso(o):
    o.material='muro'
    o.superficie([[(-M,0,0),(M,0,0)],[(-M,0,-5100),(M,0,-5100)]],1.35)
    # Duela como en la recámara. Se pierde parte de la junta en la zona de paso.
    for k in range(1,22):
        z=-229*k
        x=-M+[517,1153,823,294,966][k%5]
        juntas=[x+i*1280 for i in range(4) if x+i*1280<M-78]
        a=juntas[0 if k%3 else 1]
        b=juntas[-1 if k%4 else -2]
        for j,v in enumerate(juntas):
            if a<v<b: continue
            if (k+2*j)%4==0 or (abs(v)<1020 and (k+j)%3==0):
                continue
            o.trazo([(v,.35,z),(v,.35,z+229)],1.06,(.02,.22))
        a=juntas[0 if k%3 else 1]
        b=juntas[-1 if k%4 else -2]
        if k%7==0:
            o.trazo([(-M,.35,z),(M,.35,z)],1.03,.04)
        else:
            o.trazo([(-M,.35,z),(a+100+(k*237)%353,.35,z)],1.16,(0,.24))
            o.trazo([(M,.35,z),(b-140-(k*351)%384,.35,z)],1.14,(0,.32))
        if k in (1,4,9,11,13):
            u=(a+150 if k%2 else b-446)
            o.gesto([(u,.35,z+145),(u+182,.35,z+150),(u+313,.35,z+139),
                (u+469,.35,z+140)],1.04,.46)
def modelo():
    o=Dibujo()
    piso(o)
    def pared(a,b,y=0,h=3160):
        o.superficie([[[x,v,z] for x,z in (a,b)] for v in (y,h)],1.72)
    i=len(o.formas)
    for s in [-1,1]:
        pared((s*M,-FONDO),(s*M,0))
        pared((s*M,0),(VENTANA+s*643,0))
    for y,h in [(0,1091),(2054,3160)]:
        pared((VENTANA-643,0),(VENTANA+643,0),y,h)
    unir(o,i,1.88)
    for s in [-1,1]:
        o.trazo([(s*M,0,0),(s*M,3160,0)],1.61,0)
        o.caja((s*(M-9),49,-FONDO/2),(18,98,FONDO),4,1.78,0)
    o.caja((0,49,-9),(2*M,98,18),4,1.94,0)
    o.juntar(casa.ventana(),(VENTANA,0,0))
    o.juntar(casa.reloj(),(M,1490,-1490),90)
    o.juntar(casa.dibujo(),(-M,1480,-1027),-90)
    o.juntar(casa.lampara(),(-81,1580,-1880))
    return o
