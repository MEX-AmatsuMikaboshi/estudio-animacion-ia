"""Giros con sólo una variable, la presión al acercarse al perfil."""
from vueltas import *
import json
import licuadora,microondas
from datetime import datetime

def medir(o,a):
    c=ajustes(o)
    # Grosor nominal de cada línea que lleva una dirección de salida.
    # Se compara antes de las oclusiones para aislar el interruptor.
    v=[(p.mean(0),t,n/np.linalg.norm(n)) for p,t,_,n in o.lineas if n is not None]
    def factores(b):
        eye=c['centro']-c['dist']*giro(b)@np.array([0.,-np.sin(np.radians(19)),np.cos(np.radians(19))])
        cos=np.array([(eye-p)@n/np.linalg.norm(eye-p) for p,t,n in v])
        s=np.clip(cos/.36,0,1)
        return np.array([(cos>.045).astype(float),s*s*(3-2*s)])
    cambios=np.abs(np.diff([factores(a+i*5) for i in range(12)],axis=0))
    return dict(lineas_con_normal=len(v),mayor_cambio_fraccion=cambios.max(axis=(0,2)).round(4).tolist(),
                cambios_mayores_a_mitad=(cambios>.5).sum(axis=(0,2)).tolist())

def comparar(d):
    datos={}
    for m,a in [(licuadora,45),(microondas,64)]:
        o=m.modelo()
        r=medir(o,a)
        r.update(inicio=a,paso=5,altura=19)
        for modo in ('corte','gradual'):
            ink=secuencia(o,a,d/m.__name__/modo,gradual=(modo=='gradual'))
            r[modo]=dict(tinta_px=ink.round(2).tolist(),maximo_porcentaje=round(float(np.max(abs(np.diff(ink)/ink[:-1]))*100),3))
        datos[m.__name__]=r
        print(r,flush=True)
    with (d/'medidas.json').open('x',encoding='utf8') as f:
        json.dump(datos,f,ensure_ascii=False,indent=2)
if __name__=='__main__':
    destino=BASE/'prueba_giro'
    if destino.exists():
        destino=BASE/'proceso'/('giro_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    comparar(destino)
