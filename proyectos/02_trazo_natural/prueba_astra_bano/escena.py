"""Dos ojos frente a la misma sección abierta del baño. Unidades en mm."""
from tinta import Dibujo, np, dibujar
from casa import pared, suelo, tapete, papel, ventana
from lavabo import lavabo, LUNA
from excusado import excusado
from toalla import toalla
from regadera import regadera

POS={'lavabo':((-934,0,0),0),'excusado':((-94,0,0),0),
     'toalla':((-1500,0,-886),-90),'regadera':((390,0,0),0)}
CAMARAS=[
    dict(ang=(12,8.0),centro=(20,1036,-560),dist=3290,foco=1192,despl=(10,-11),grosor=.97),
    dict(ang=(-14.5,19),centro=(-110,1030,-560),dist=3140,foco=1205,despl=(-6,-5),grosor=.96)]
VISTAS={'excusado':[(29,18),(-49,14),(-15,48)],'lavabo':[(7,11),(-32,8),(-3,44)],
        'regadera':[(-16,5),(-37,14),(-9,32)],'toalla':[(-14,5),(41,13),(-32,30)]}

def muebles():
    return dict(lavabo=lavabo(),excusado=excusado(),toalla=toalla(),regadera=regadera())

def reflejar(o):
    a=Dibujo()
    vec=np.array([1,1,-1])
    origen=[0,0,LUNA*2]
    a.formas=[(p*vec+origen,f,w) for p,f,w in o.formas]
    a.lineas=[(p*vec+origen,w,t,None if n is None else n*vec) for p,w,t,n in o.lineas]
    a.materiales=o.materiales.copy()
    return a

def montar(m):
    o=Dibujo()
    o.juntar(pared(1950,semilla=21),(-1500,0,-1950),-90)
    o.juntar(m['toalla'],*POS['toalla'])
    # Pared de la entrada, fuera de campo. En las tomas se abre esta pared.
    enfrente=Dibujo()
    enfrente.juntar(o)
    enfrente.juntar(pared(3000,semilla=31),(1500,0,-1950),180)
    for x in [-601,251]:
        enfrente.caja((x,1040,-1934),(52,2080,32),4,2.52,1.42)
    enfrente.caja((-175,2060,-1934),(811,40,32),4,2.4,1.32)
    reflejo=reflejar(enfrente)
    # Se omite la línea de la esquina reflejada para despejar la luna.
    reflejo.formas=[(p,f,0 if mat=="muro" else w) for (p,f,w),mat in zip(reflejo.formas,reflejo.materiales)]
    suelo(o)
    o.juntar(pared(1890,semilla=32),(-1500,0,0))
    o.juntar(pared(830,semilla=26),(1500,0,-1120),90)
    for k in [-1,1]:
        o.material="madera"
        o.caja((k*1490,1375,-1925),(82,2750,62),5,2.77,1.41)
        o.caja((k*1450,1375,-1942),(26,2750,32),4,2.53,1.38)
    ventana(o)
    o.juntar(papel(),(-477,569,0))
    o.juntar(tapete(),(-928,0,-698),-6)
    for n in ('regadera','lavabo','excusado'):
        o.juntar(m[n],*POS[n])
    return o,reflejo

def toma(esc,i):
    return dibujar(esc[0],tam=(1920,1080),reflejo=esc[1],**CAMARAS[i])
