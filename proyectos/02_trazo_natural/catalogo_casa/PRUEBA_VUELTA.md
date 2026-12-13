# La prueba pendiente de la línea: ¿brinca, parpadea o se corta al girar?

> **Nota del 2026-12-12 en la noche:** estas medidas son de los primeros 45 objetos. Once objetos del catálogo se cambiaron después (encargo 45); sus medidas nuevas están en `../prueba_claude_correcciones/RESULTADO.md`.

Encargo 43, 2026-12-12. Era el límite que quedó escrito en `docs/COMO_DIBUJAMOS.md`: "falta comprobar que la línea no brinque al mover la cámara". **Aquí solo se mide y se cuenta; no se arregla nada.**

## Cómo se midió

Cada objeto da una vuelta completa de 72 cuadros: 5° entre cuadro y cuadro, cámara a 20° de altura, 720 px y la misma escala en toda la vuelta (`vuelta.mp4` en su carpeta). Al dibujar cada cuadro, `generar.py` mide tres cosas simples [MEDIDO]:

- **Tinta**: cuánto negro tiene el cuadro.
- **Parpadeo**: cuánto se aparta la tinta de un cuadro del promedio de sus dos vecinos, en % de la tinta media del objeto. Si el objeto gira parejo, da casi 0. Si una línea aparece o se borra en un solo cuadro, da un pico.
- **Pedazos**: cuántos trazos sueltos hay en el cuadro. Si de un cuadro al siguiente salen muchos más, alguna línea se partió en pedacitos.

La tabla completa de los 45 está en [`prueba_vuelta/medidas.md`](prueba_vuelta/medidas.md), del peor al mejor. Luego se miraron a tamaño completo cuadros seguidos alrededor de los picos.

## Los cinco objetos elegidos, muy distintos

| Objeto | Por qué | Parpadeo medio | Peor parpadeo (cuadro, giro) | Lo que se ve en esos cuadros |
|---|---|---|---|---|
| Bicicleta | Alambres finos y ruedas | 0.76 % | 6.51 % (54, 270°) | La bici queda de frente: la rueda de adelante se aplasta en una raya y la imagen se aligera de golpe |
| Tendedero | Tela tendida, muy largo | 1.04 % | 14.26 % (18, 90°) | Toda la ropa se junta en una sola raya enredada y en el cuadro siguiente se abre hacia el otro lado |
| Jarra | Vidrio y curvas | 0.49 % | 2.66 % (18, 90°) | El asa pasa de anillo a barra delgada; lo demás no cambia |
| Planta | Forma viva | 0.96 % | 3.18 % (55, 275°) | Una hoja grande queda de canto; los cortes se juntan en una raya |
| Ropero | Caja con una puerta abierta | 2.14 % | 10.67 % (19, 95°) | Al pasar de 90° a 95°, las bisagras, las jaladeras y el canto de enfrente se borran juntos, en un solo cuadro |

Los tres cuadros alrededor del peor pico de cada uno: [`prueba_vuelta/lamina_cinco.png`](prueba_vuelta/lamina_cinco.png).

## Qué se encontró, en palabras sencillas

1. **La línea no tiembla.** Las líneas de adentro (vetas, pliegues, costuras) se quedan pegadas a su superficie de un cuadro al siguiente: en el ropero, las vetas del costado son las mismas en 90°, 95° y 100° ([cuadros](prueba_vuelta/ropero_cuadros_18-20.png)). Fuera de los picos, la tinta cambia poco: el parpadeo medio va de 0.16 % (cubeta y taza) a 2.14 % (ropero).
2. **Los picos caen cuando el objeto queda de canto.** En 37 de los 45 objetos, el peor pico está a 10° o menos de 0°, 90°, 180° o 270°, que es cuando una cara grande se ve justo de lado. Mediana del peor pico cerca de esos giros: 5.9 %; lejos de ellos: 2.4 % [MEDIDO]. Ahí pasan tres cosas:
   - **Lo plano se aplasta en un solo cuadro.** Una puerta, un espejo, una sábana o una rueda se vuelven una raya y al siguiente cuadro se abren otra vez. Es geometría, como pasaría con un objeto de verdad, pero en dibujo de línea se ve como un brinco.
   - **Lo chico de una cara se apaga todo junto.** Cuando una cara deja de verse, sus bisagras, jaladeras o tornillos desaparecen en el mismo cuadro (ropero de 90° a 95°).
   - **La orilla de una cara casi de canto se parte en pedacitos.** En el librero, de 75° a 85° el frente de las repisas queda como rayitas sueltas junto al costado ([cuadros](prueba_vuelta/librero_cuadros_15-17.png)); los pedazos suben de golpe en 119. Saltos parecidos se midieron en la regadera (+155), el mueble de la tarja (+121), la escalera (+117) y el anaquel (+116); esos no se miraron uno por uno y puede que tengan otra causa [SIN VERIFICAR].
3. **En la tela sí hay parpadeo de verdad, lejos de esos giros.** La mochila tiene su peor pico (7.11 %) en el cuadro 51 (255°), que no es de canto. Ahí los tirantes ganan y pierden una línea, y la silueta derecha de la tela sale dentada en el cuadro 52 ([cuadros](prueba_vuelta/mochila_cuadros_50-52.png)). La mesa chica de la cocina (6.08 % en el cuadro 47) y la toalla (5.52 % en el 57) tienen picos parecidos lejos de los ejes: también son de tela.

## Los peores casos

| | Objeto | Medida | Qué pasa |
|---|---|---|---|
| 1 | Tendedero | parpadeo 14.26 %, cuadro 18 | De canto, toda la ropa se vuelve una raya por un cuadro |
| 2 | Alacena | parpadeo 11.94 %, cuadro 17; cambio de 27 % entre dos cuadros | La puerta abierta queda de canto y el frente se apaga |
| 3 | Librero | parpadeo 11.67 %, cuadro 18; +119 pedazos | Las repisas se parten en rayitas antes de quedar de canto |
| 4 | Ropero | parpadeo 10.67 %, cuadro 19 | Bisagras, jaladeras y canto se borran de un cuadro al otro |
| 5 | Lavabo | parpadeo 10.58 %, cuadro 53 | El espejo queda de canto y casi desaparece |
| Tela | Mochila | parpadeo 7.11 %, cuadro 51, lejos de los ejes | Tirantes y silueta ganan y pierden líneas |

Los que mejor giran son la cubeta y la taza (parpadeo máximo menor a 0.8 %), el trompo, la escoba, el frutero y el lavadero (menos de 2.4 %).

## Límites de esta prueba

- La medida es la tinta total. Una línea que se mueve de lugar sin cambiar su largo no se detecta; por eso se miraron los cuadros a ojo alrededor de los picos.
- Son pasos de 5°. Una vuelta animada de verdad tiene pasos más chicos; los cortes cerca de los giros de canto durarían más cuadros, pero cada uno cambiaría menos.
- Solo un objeto girando solo, a 20° de altura y a 720 px. No se probó la cámara moviéndose dentro de un cuarto.
- La mesa de comedor de Claude usa otro motor (`motor.py` del encargo 34); su parpadeo (4.74 %) no se compara con el resto de la misma manera.

## Repetir

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/prueba_vuelta.py bicicleta tendedero jarra planta ropero
python -I -B proyectos/02_trazo_natural/catalogo_casa/cuadros.py librero 15 16 17
```
