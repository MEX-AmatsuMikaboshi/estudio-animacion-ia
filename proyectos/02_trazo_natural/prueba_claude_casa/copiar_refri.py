"""Copia TAL CUAL el refrigerador de Astra a refri_astra.py (sólo lee el archivo de Astra).

  python -I -B proyectos/02_trazo_natural/prueba_claude_casa/copiar_refri.py
"""
from pathlib import Path

AQUI=Path(__file__).resolve().parent
ORIGEN=AQUI.parent/'prueba_astra_objetos'/'comedor.py'

CABEZA='''"""Refrigerador de Astra 6.3, copiado TAL CUAL de prueba_astra_objetos/comedor.py (encargo 32;
el usuario ya lo aprobó). Se copiaron sin cambiar ni un carácter las funciones frente, iman,
recado, nopal y refrigerador (de la línea {linea} al final). Lo copió copiar_refri.py y
generar.py comprueba que la geometría sea idéntica a la del archivo de Astra importado.
"""
from tinta import Dibujo, anillo, aro, curva, np, pi

'''

CABEZA_SILLA='''"""Silla de Astra 6.3, copiada TAL CUAL de prueba_astra_objetos/comedor.py (asiento y silla,
líneas {a} a {b}) y, de prueba_astra_objetos/recamara.py, las funciones gauss y veta que usa.
Lo copió copiar_refri.py; generar.py comprueba que la geometría sea idéntica.
"""
from tinta import Dibujo, anillo, aro, curva, np, pi

'''

if __name__=='__main__':
    lineas=ORIGEN.read_text(encoding='utf8').splitlines(keepends=True)
    i=next(k for k,l in enumerate(lineas) if l.startswith('def frente('))
    (AQUI/'refri_astra.py').write_text(CABEZA.format(linea=i+1)+''.join(lineas[i:]),encoding='utf8')
    print('refri: copiadas',len(lineas)-i,'líneas desde la',i+1)
    # La silla: de "def asiento(" hasta antes de "def frente(".
    a=next(k for k,l in enumerate(lineas) if l.startswith('def asiento('))
    rec=(AQUI.parent/'prueba_astra_objetos'/'recamara.py').read_text(encoding='utf8').splitlines(keepends=True)
    g=next(k for k,l in enumerate(rec) if l.startswith('def gauss('))
    m=next(k for k,l in enumerate(rec) if l.startswith('def madera_cama('))
    texto=CABEZA_SILLA.format(a=a+1,b=i)+''.join(rec[g:m])+''.join(lineas[a:i])
    (AQUI/'silla_astra.py').write_text(texto,encoding='utf8')
    print('silla: líneas',a+1,'a',i,'y gauss/veta de recamara.py',g+1,'a',m)
