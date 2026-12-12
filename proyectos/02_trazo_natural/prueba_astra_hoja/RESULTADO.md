# Una hoja al caer

Abre [hoja_final.mp4](hoja_final.mp4) (4,75 s). Sigue la ramita. Hacia **0,9 s** el borde se levanta mientras la hoja aún avanza. Cerca de **2 s** aparece el dorso. Desde **3,125 s** mira cómo baja la esquina izquierda después del primer roce. La [tira final](tira_final.png) amplía ese momento.

## Qué cambié

- [v1](v1.mp4) repetía el vaivén cada 17 cuadros y patinaba al llegar. En [v2](v2.mp4) varié el empuje y retrasé las puntas.
- En v2 la hoja pasaba demasiado tiempo de canto y la línea se cortaba. En [v3](v3.mp4) corregí el borde y repartí el apoyo entre varios cuadros.
- En la **final** acorté el vuelo, varié la aceleración y redondeé las puntas. [DECISIÓN DE DISEÑO] La ramita identifica una cara. Los cuadernos y el lápiz dan escala.

**Lo menos convincente** es lo rápido que se endereza en la segunda vuelta. La [servilleta](servilleta.mp4) tarda más y se ondula más, pero repite el orden de los virajes. [SIN VERIFICAR] Los tiempos y la rigidez frente a materiales reales.

## Comprobaciones

| Estado | Evidencia |
|---|---|
| APROBADA | Decodifiqué los cinco MP4 y revisé sus cuadros en orden. Todos miden 1920 × 1080 a 24 fps. Solo procesador. |
| APROBADA | La hoja toca en el cuadro 75 y la servilleta en el 95. Mantienen apoyo y terminan con 23 y 18 cuadros idénticos. |
| FALLIDA en v2 · APROBADA desde v3 | La prueba de relleno señaló cortes de línea. Los confirmé en los cuadros 55 y 56 de v2. |
| APROBADA | Probé tamaño, peso y rigidez por separado con [los mismos datos](movimiento.json) y [la misma función](caida.py). Al repetir, coincidieron los 15 archivos. |
| BLOQUEADA | Lectura del periódico original. Revisé los 49 dibujos del respaldo local de igual tamaño y fecha. |
| NO EJECUTADA | Valoración del usuario. |

Desde aquí, `python -B -X utf8 generar.py` regenera todo en una carpeta nueva. [Revisión](REVISION.md) · [Mediciones](comprobaciones.json) · [Criterios previos](CRITERIO.md).

**Fuentes.** [TESSA, p. 27](https://www.open.edu/openlearncreate/mod/resource/view.php?id=156720#page=27) describe el vaivén. [Pesavento y Wang, pp. 1–2](https://dragonfly.tam.cornell.edu/publications/2004_PRL_Pesavento_Wang.pdf#page=1) muestran la recuperación de altura. [Lasseter, pp. 39–41](https://users.cs.northwestern.edu/~animation/Lasseter_1987.pdf#page=5) explica el retraso entre partes y el espaciado.
