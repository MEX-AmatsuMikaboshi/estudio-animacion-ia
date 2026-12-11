---
id: linea.de_computadora
titulo: Por qué una línea se ve "de computadora" y cómo evitarlo
tipo: concepto
etapa: douga
roles: [dibujante, revisor, director]
nivel: fundamento
estado: borrador
relaciones:
  - se_verifica_con: linea.contra_humanos
  - se_relaciona_con: linea.grosor_y_puntas
  - se_relaciona_con: linea.cantos_redondeados
  - se_relaciona_con: linea.esquinas
  - se_relaciona_con: linea.sombra_douga
  - se_relaciona_con: cabeza.imperfecciones
etiquetas: [linea_limpia, douga, clean_up, computadora, navaja, grosor_parejo, volumen, 線の強弱, sin_color]
fuentes: [Visión del estudio 2026-12-02, NAFCA 5・6級動画注意事項 pp. 1 y 3, Toei PERO'S REPORT 2024 pp. 37-38, Kyoto Animation escuela 2020-06, Toon Boom Cleaning Animation, Proko How to Draw with Line Weight, pruebas T14 T23 T36 T41 T70]
---

# Por qué una línea se ve "de computadora" y cómo evitarlo

Esta ficha explica **qué delata** que un dibujo lo hizo una máquina y no una persona, y manda a las fichas que lo corrigen. Junta lo que dijo el usuario y lo que probó el bucle nocturno en la línea limpia (T36), la línea v2 (T41) y la comparación contra dibujos humanos (T70). Todo es para la etapa de **douga** (動画, la línea final limpia), **sin color**.

## Lo que pidió el usuario

- **2026-12-02, ~00:40:** pidió pasar del boceto a dibujos "más finos y con detalle", como los de **dibujantes que trabajan en programas de computadora**: contornos bien hechos y curvas limpias ("más perfectas", entre comillas). No realista. Fuente: `VISION_DEL_ESTUDIO.md`.
- **2026-12-02, ~17:00:** al ver la línea limpia dijo que **se veía demasiado perfecta, "de computadora"**. Ejemplo: la boca de la taza dentro del refrigerador se veía **filosa**, no redondita. Pidió **suavizar y redondear** las esquinas y bordes que lo necesiten, y que se vea **volumen**, no algo plano o afilado. Fuente: `VISION_DEL_ESTUDIO.md`.
- La meta **no** es el trazo de libreta (eso ya es el boceto). La meta es **una persona dibujando en computadora**: línea limpia, pero con vida.
- **Sin color por ahora:** todo va en línea negra o gris.

En resumen: el usuario quiere dos cosas a la vez. **Limpia** (sin temblor ni cortes de boceto) y **no mecánica** (sin bordes de navaja ni grosor parejo).

## De dónde sale nuestra línea (y por qué tiende a verse mecánica)

- [CÁLCULO] Un **esqueleto 3D invisible** calcula dónde cae cada arista y cada silueta en el papel con una cámara con perspectiva (`herramientas/trazo_espacio3d.py`). Luego un planeador ordena los trazos y **la mano** (la red entrenada, en CPU) los dibuja encima. Al final, una **pasada de tinta** convierte el boceto en línea limpia. Ruta: `proyectos/02_trazo_natural/nivel_4_3d/NOTAS.md`.
- Claude le explicó al usuario que lo que da el "aspecto 3D" es **la perspectiva exacta, los bordes de navaja y la línea pareja** (`VISION_DEL_ESTUDIO.md`, 2026-12-02). La perspectiva exacta se queda; los otros dos son los que hay que corregir.
- [MEDIDO] Ya en T14 el bucle avisó que las siluetas salían "muy redondas" porque la mano se apartaba de la guía solo 0,3 px de media, y que eso podía verse "de computadora". Ruta: `proyectos/02_trazo_natural/nivel_4_3d/NOTAS.md`.

## Las señales de una línea "de computadora"

| Señal | Qué se ve | Qué midió el bucle | Ficha que lo corrige |
|---|---|---|---|
| **Grosor parejo** | Contorno, juntas y detalles con el mismo grosor; nada se ordena | [MEDIDO] La línea v2 original variaba su grosor 0,165 en el centro del trazo; los diseñadores humanos de OpenSketch, 0,276 (mediana). Ruta: `nivel_8_linea_limpia/contra_humanos/RESULTADO.md` | [[linea.grosor_y_puntas]] |
| **Canto de navaja** | Dos superficies que se juntan de golpe; el borde de una taza parece cuchilla | [DECISIÓN DE DISEÑO] El bucle vio que el modelo anterior juntaba dos superficies de golpe y por eso la tinta dibujaba una arista dura. Ruta: `investigacion/14_trazo_natural/volumen_y_bordes/fuentes.md` | [[linea.cantos_redondeados]] |
| **Puntas romas** | El trazo empieza y termina con el mismo grosor, como cortado con tijera | [MEDIDO] Con la línea v2, los arcos de detalle de la taza ya terminan al 28–29 % de su grosor central (T41). Ruta: `nivel_8_linea_limpia/volumen/RESULTADO.md` | [[linea.grosor_y_puntas]] |
| **Esquinas exactas** | Todas las líneas se tocan justo en el punto; ninguna se pasa ni se queda corta | [MEDIDO] Distancia típica entre las dos puntas de una esquina: 0,15 % del lado mayor del dibujo en la línea v2, contra 0,65 % en los humanos. Ruta: `nivel_8_linea_limpia/contra_humanos/RESULTADO.md` | [[linea.esquinas]] (propuesta) |

- [MEDIDO] La **cantidad total de línea** no es la señal principal: la línea v2 dibuja **menos** línea que la mediana humana (8,2 contra 15,0 veces el lado mayor), pero queda dentro del rango de los dibujos humanos uno por uno (5,14 a 61,60). Ruta: `nivel_8_linea_limpia/contra_humanos/RESULTADO.md`.

## Lo que dice la industria de la línea final

- **Fuente confirmada.** NAFCA, *アニメータースキル検定 5・6級動画注意事項*:
  - p. 1: la calidad del dōga (clean-up, pasar en limpio) afecta mucho la calidad de la obra; hay que cuidar que **no falten líneas** para que acabado pueda pintar.
  - p. 3: al calcar, no se debe perder el matiz (ニュアンス) del dibujo clave; el dibujo debe tener **contraste de fuerza** (メリハリ); hay que buscar que **solo con línea** se note la diferencia de textura entre pelo, arrugas de ropa, coches o armas; y en el intercalado **no** se trazan líneas a la mitad "de forma mecánica": hay que **pensar en volumen** (立体的に).
- **Fuente del bucle (no la pude abrir).** Toei Animation, *PERO'S REPORT 2024*, pp. 37–38: el genga fija poses y composición; el douga enlaza esas poses y, según su academia, da forma a la línea que ve el público.
- **Fuente del bucle (no la pude abrir).** Escuela de Kyoto Animation, diario de junio de 2020: un alumno ordena la línea y conserva el matiz del dibujo clave cuidando la presión y la oscuridad.
- **Fuente del bucle (no la pude abrir).** Toon Boom, *Cleaning Animation*: en digital, una capa de tinta sobre el boceto deja zonas cerradas que se pueden pintar.
- **Fuente confirmada.** Stan Prokopenko, *How to Draw with Line Weight*, sección «Emphasize Shape»: el contorno va grueso, el interior medio y los detalles más pequeños, lo más fino.

La idea común: **la línea limpia no es una línea pareja**. Ordena qué es contorno y qué es detalle, conserva el gesto del dibujo de origen y piensa en volumen.

## Cómo se evita, en orden

1. **Redondear la pieza en 3D** donde el objeto real es redondo (labio de una taza, canto de una mesa). No se arregla borroneando la tinta. Ver [[linea.cantos_redondeados]].
2. **Dar jerarquía de grosor:** contorno más grueso que juntas y detalles. Ver [[linea.grosor_y_puntas]].
3. **Hacer que el grosor siga la luz y el volumen:** más grueso del lado de la sombra y donde las cosas se tocan; más fino del lado de la luz. Ver [[linea.grosor_y_puntas]].
4. **Afinar las puntas** de los trazos abiertos.
5. **Separar las sombras** en líneas grises aparte, no en la línea negra. Ver [[linea.sombra_douga]].
6. **Medir contra dibujos humanos** antes de decir que mejoró. Ver [[linea.contra_humanos]].
7. Solo si el usuario lo aprueba: **remates de esquina** más sueltos (propuesta T77). Ver [[linea.esquinas]].

## Lo que no se busca

- **Temblor de libreta** en la línea final. Los cortecitos de tinta del boceto le gustaron al usuario *como boceto* (`VISION_DEL_ESTUDIO.md`, 2026-12-02 ~00:40), pero en la línea limpia son defectos.
- [MEDIDO] En el lavabo (T36), los cortes de tinta de 2 px o más bajaron de 417 a 6 y, tras el pulido, a **0** en las seis vistas y en los 110 dibujos del giro. Rutas: `nivel_8_linea_limpia/lavabo/RESULTADO.md` y `lavabo/pulido/RESULTADO.md`.
- [MEDIDO] La línea limpia también limitó los **repasos** (pasar dos veces sobre la misma línea). Los diseñadores repasan cerca del 43 % de sus contornos en los bocetos de presentación; para tinta final el bucle los limitó al 8 % de los trazos [DECISIÓN DE DISEÑO]. Ruta: `nivel_4_3d/contorno_limpio/RESULTADO.md`.

## Para el agente

- SI vas a entregar línea final ENTONCES revisa las cuatro señales de la tabla: grosor parejo, canto de navaja, puntas romas y esquinas exactas.
- SI un borde se ve filoso y el objeto real es redondo ENTONCES cambia el modelo 3D (radio), no la tinta.
- SI todas las líneas tienen el mismo grosor ENTONCES aplica la jerarquía y el grosor según la luz de [[linea.grosor_y_puntas]].
- SI hay cortes de tinta en la línea limpia ENTONCES trátalos como error, no como "toque humano".
- SI quieres decir que la línea "se ve más humana" ENTONCES mídelo con [[linea.contra_humanos]] y deja la decisión final al usuario.
- SI vas a usar la línea ajustada de T70 o las esquinas de T77 ENTONCES pregunta primero: son **propuestas sin aprobar**.
- SI piensas agregar color ENTONCES no: el usuario pidió **sin color por ahora**.

## Errores comunes

- Confundir "limpia" con "perfecta": curvas sin variación, grosor constante, esquinas exactas.
- Arreglar un canto filoso con borroneo o con una línea más gruesa en vez de redondear la pieza.
- Meter temblor o cortes de boceto en la línea final para que "parezca humana".
- Decir que algo "ya se ve humano" sin medirlo ni enseñarlo al usuario.
- Aplicar las propuestas T70 o T77 a escenas sin aprobación.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| `VISION_DEL_ESTUDIO.md`, 2026-12-02 ~00:40 y ~17:00 | Lo que pidió el usuario: línea de persona en computadora, sin bordes filosos, con volumen, sin color | Documento del estudio |
| NAFCA, *アニメータースキル検定 5・6級動画注意事項*, pp. 1 y 3. https://nafca.jp/wp-content/uploads/2024/08/%E4%BD%9C%E7%94%BB%E6%B3%A8%E6%84%8F%E4%BA%8B%E9%A0%850916.pdf | Calidad del dōga; no perder el matiz; textura solo con línea; no intercalar de forma mecánica | Confirmada el 2026-12-04 (leí el texto del PDF). El bucle citaba este documento para las líneas de sombra; lo de la p. 3 lo añadí yo |
| Stan Prokopenko, *How to Draw with Line Weight*, «Emphasize Shape». https://www.proko.com/course-lesson/how-to-draw-with-line-weight | Contorno grueso, interior medio, detalle fino | Confirmada el 2026-12-04 |
| Toei Animation, *PERO'S REPORT 2024*, pp. 37–38. https://corp.toei-anim.co.jp/ja/ir/library/PEROS_REPORT/main/07/teaserItems1/0/linkList/00/link/PEROS%20REPORT%202024.pdf#page=20 | Genga y douga; el douga da forma a la línea que se ve | Solo del bucle (el PDF pasa de 10 MB y no lo pude leer) |
| Kyoto Animation, diario de su escuela, junio de 2020. https://www.kyotoanimation.co.jp/school/blog/?m=202006 | Ordenar la línea conservando presión y oscuridad del dibujo clave | Solo del bucle (la dirección da error 404) |
| Toon Boom, *Cleaning Animation*, lección T-HFND-006-010. https://learn.toonboom.com/modules/introduction-to-animation1/topic/cleaning-animation1 | Capa de tinta sobre el boceto para tener zonas cerradas | Solo del bucle (el sitio respondió 403) |

Resultados medidos citados (todos en `proyectos/02_trazo_natural/`): `nivel_4_3d/NOTAS.md` (T14), `nivel_4_3d/contorno_limpio/RESULTADO.md` (T23), `nivel_8_linea_limpia/lavabo/RESULTADO.md` y `lavabo/pulido/RESULTADO.md` (T36), `nivel_8_linea_limpia/volumen/RESULTADO.md` (T41), `nivel_8_linea_limpia/contra_humanos/RESULTADO.md` (T70).

## Pendiente de verificar

- Nadie ha comprobado con personas si la línea v2 "ya no se ve de computadora". La revisión del usuario es la única lectura humana.
- Falta una fuente de anime que diga **cuánto** varía el grosor en un dōga real; todas las cifras son de diseñadores industriales (OpenSketch) o decisiones nuestras.
- Leer las páginas de Toei, Kyoto Animation y Toon Boom que no se pudieron abrir.
