# T38 · Un ficus en línea limpia

[Detalle de la hoja a 1080p](detalle_1080p.png) · [Ocho vistas](hoja_vistas.png) · [Giro completo](giro_1080p.mp4) · [Tira del MP4](tira_mp4.png)

[DECISIÓN DE DISEÑO] Elegí una planta en maceta inspirada en *Ficus elastica*. Tiene diez hojas orientadas a distintas alturas y una rama lateral. Las hojas son curvas, con un borde más oscuro, un nervio central firme y seis pares de laterales por hoja. El tallo y los pecíolos quedan unidos por sus superficies. La mano del estudio aporta parte del movimiento y de la presión al entintado. La forma y el tapado salen del mismo modelo 3D en todos los ángulos. Simplifiqué la cantidad de nervaduras para que se distingan en pantalla. [National Parks Board, «Foliage»](https://www.nparks.gov.sg/florafaunaweb/flora/2/9/2906) · [Royal Botanic Gardens Victoria, «Treatment»](https://hortflora.rbg.vic.gov.au/taxon/ad8d6830-5340-11e7-b82b-005056b0018f)

| Prueba | Resultado |
|---|---|
| Construcción | **APROBADA.** [MEDIDO] Diez hojas y 120 nervaduras laterales ancladas. La rama y los diez pecíolos nacen dentro de su soporte. La unión más cercana a un borde todavía queda 2,51 mm dentro. El error de las bases es de 0 mm a la precisión del informe y el retorno de los anclajes, de 0 px. |
| Bordes y uniones | **APROBADA.** [MEDIDO] Cero cortes mayores de 2 px en los bordes visibles y en las uniones muestreadas del giro y la toma cercana. De 91 404 muestras de unión, 10 918 quedaron detrás de otra parte. La vista elevada adicional también dio cero cortes. |
| Plano cercano | **APROBADA.** [MEDIDO] Las 12 laterales de la hoja de prueba superaron el criterio de separación. Las dos más finas, de **0,45 px nominales**, aparentan 1,12 y 1,19 px en la imagen fija al medir el surco de contraste. |
| Giro decodificado | **APROBADA.** [MEDIDO] 146 cuadros de 1920 × 1080 a 24 cuadros/s, con 73 dibujos, incluido el retorno. Las dos laterales nominales de **0,45 px** se distinguen en **60 y 94 cuadros**. Su grosor aparente mediano en los cuadros legibles fue de 1,21 y 1,16 px. |
| Solapes | **APROBADA.** [MEDIDO] Una lateral de 0,45 px perdió todas las muestras centrales de visibilidad en 16 rumbos distintos y recuperó al menos una muestra a 5°, 105°, 225° y 280°. La línea sigue anclada a la misma hoja durante todo el giro. |

En la imagen cercana se distingue dónde nace cada lateral y dónde afina antes del margen. En el perfil, varias hojas se acortan y se leen como filos. En la toma elevada vuelven a abrirse y se distingue mejor qué hojas nacen en el tallo principal o en la rama lateral. El valor de 0,45 px es el pincel más fino ensayado. La lectura cambia con el ángulo, la luz y la compresión.

**[MEDIDO]** La mano aprendida produjo 13 009 de los 14 049 trazos de boceto que alimentan el entintado del giro y la toma cercana. Los perfiles donde una hoja curva se tapa a sí misma también se apoyan en la máscara de la superficie.

El examen de naturalidad de follaje queda **NO EJECUTADO**. Hace falta una muestra humana del mismo motivo para compararla en condiciones equivalentes. El diseño queda para revisión del usuario. [Criterio de la prueba](criterio.md)

Desde la raíz del estudio, en CPU:

```powershell
python -I -B proyectos/02_trazo_natural/escalon_3_organico/planta_linea_limpia/generar.py
```

[Medidas por dibujo y cuadro decodificado](medidas.json) · [Construcción 3D](modelo.py)

## Referencia humana · vuelta 37

**EJECUTADA** como diagnóstico espacial para diez bordes de hoja aislados, contra 120 contornos humanos y otros 120 de control. [MEDIDO] El hueco mediano del cierre es 0 % del lado en el ficus y 4,52 % en los contornos humanos. La longitud mediana es 2,764 frente a 2,717 lados. El desvío local es 0,335 % frente a 0,358 %. En la hoja mezclada se reconoce el ficus por su cierre y la silueta repetida. El examen del movimiento y de las nervaduras finas queda BLOQUEADO por falta de una referencia equivalente. [Método, medidas y fuentes](../referencia_humana/RESULTADO.md).
