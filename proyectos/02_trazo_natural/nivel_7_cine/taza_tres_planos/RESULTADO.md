# T34 · La taza que cae, en tres planos

La escena empieza con un general que sitúa la taza junto al libro. En el plano medio se lee el último apoyo en el canto y la caída. El corte al detalle coincide con el primer golpe y se queda el tiempo necesario para ver el rebote, la rodada y la taza quieta.

[Video en color](taza_tres_planos.mp4) · [Guion gráfico de seis viñetas](guion_grafico.png) · [Tira de ocho cuadros](tira.png) · [Posición, lente y duración de cada cámara](planos.json).

## Qué se ve

En la tira, el turquesa permite encontrar la taza desde el general. El canto de la mesa sigue visible hasta que la taza está en el aire. En el detalle, la separación entre la taza y su sombra deja leer el rebote, y el hueco del asa se reduce al rodar. El corte al detalle hace visible el golpe, aunque el salto de escala se siente brusco. El brillo todavía se ve como una franja recta sobre el costado. La lectura del ritmo y la preferencia de color quedan para el usuario.

[DECISIÓN DE DISEÑO] Usé tres cámaras fijas, con cortes sobre el deslizamiento y sobre el primer golpe. Reutilicé las 41 poses de T30 y el dibujo con la mano del director v6. Apliqué la luz fija y la paleta turquesa de T33, con un brillo más estrecho. La mesa y el libro llevan tonos más apagados. La sombra proyectada de la taza se usa sobre el tablero y, cuando baja su centro, sobre el piso. [Caída original](../../nivel_5_movimiento/taza_cae/RESULTADO.md) · [Primera prueba de color](../../nivel_6_color/RESULTADO.md) · [Propuesta de cámara](../../../../investigacion/14_trazo_natural/cine/propuesta_camara.md).

## Comprobaciones

| Prueba | Estado y resultado |
|---|---|
| Montaje y exposición | **APROBADA.** [MEDIDO] FFmpeg decodificó todo el MP4 de 960 × 540. Hay 82 cuadros consecutivos a 24 por segundo y 41 pares idénticos, con duración de 3,42 s. Los cortes son en los cuadros 18 y 44, a 0,75 s y 1,83 s. El segundo entra en la pose del primer golpe de T30. |
| Dirección y encuadre | **APROBADA.** [MEDIDO] Las tres cámaras quedan del mismo lado del eje. En los intervalos medidos, la taza avanza 43 px hacia la derecha en el general y 65 px en el medio. Queda completa en el marco, con un margen mínimo de 21,5 px en el cuadro 48. Al cortar, el cambio de encuadre mueve su centro 111 px y 93 px hacia la izquierda, respectivamente. |
| Forma | **APROBADA.** [MEDIDO] La mayor desviación media de la tinta en una vista fue el 0,268 % del diámetro proyectado. El máximo del criterio era 2 %. La mano dibujó 2 759 de 2 759 trazos de la taza. |
| Visibilidad y pintura | **APROBADA.** [MEDIDO] Rayos y proyección coincidieron en las 2 959 066 comparaciones de guías y tinta. El control de pintura tuvo 65 181 comparaciones sin desacuerdos sobre cuál pieza se ve. Se apartaron 9 empates de profundidad en este último control. |
| Revisión del estilo | **NO EJECUTADA** por el usuario. Abrí el guion gráfico, la tira en color y ocho cuadros extraídos del MP4. El juez de naturalidad y la revisión externa quedan **NO EJECUTADOS** para esta prueba de montaje. |

[Criterio escrito antes de dibujar](criterio.md) · [Mediciones por dibujo y huellas del MP4 decodificado](examen.json).

## Regenerar

Desde la raíz del estudio, en CPU.

```powershell
python -B -I proyectos/02_trazo_natural/nivel_7_cine/taza_tres_planos/generar.py
```
