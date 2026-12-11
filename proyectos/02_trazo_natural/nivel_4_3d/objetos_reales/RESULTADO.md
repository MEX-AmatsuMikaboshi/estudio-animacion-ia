# T22 · Tres objetos desde todos los ángulos

La taza, el balón y el libro tienen una hoja de 24 vistas, a ocho giros y tres alturas. Cada video empieza con el dibujo trazo por trazo, da una vuelta a la altura de los ojos, sube sin dejar de girar, da otra vuelta desde arriba y acaba con la cámara casi encima.

| Objeto | Vuelta | Dibujos |
|---|---|---|
| Taza de café | [MP4](taza/vuelta.mp4) · [GIF](taza/vuelta.gif) | [24 vistas](taza/hoja_vistas.png) · [Tira](taza/tira.png) |
| Balón de fútbol | [MP4](balon/vuelta.mp4) · [GIF](balon/vuelta.gif) | [24 vistas](balon/hoja_vistas.png) · [Tira](balon/tira.png) |
| Libro de tapa dura | [MP4](libro/vuelta.mp4) · [GIF](libro/vuelta.gif) | [24 vistas](libro/hoja_vistas.png) · [Tira](libro/tira.png) |

## Qué cambia al girar

- **Taza.** El asa reaparece por el otro lado, después de quedar completamente detrás del cuerpo en 18 de las 81 vistas a la altura de los ojos. Desde arriba aparecen el doble borde y el fondo. La primera vuelta alta, a 55°, dejaba ver el centro del fondo en solo 13 de 72 giros de la comprobación aislada. A 62° se ve en los 72. En la entrega final, el centro quedó oculto en las 89 vistas a nivel o desde abajo y visible en las 102 vistas a 62° o más. [MEDIDO] [Prueba de alturas](taza/desarrollo_altura.json).
- **Balón.** Los 12 pentágonos y 20 hexágonos se obtienen al cortar los vértices de un icosaedro a un tercio de sus aristas. Cada costura se comparte entre dos paneles y se dibuja una sola vez. Sus puntos se guardan sobre la esfera, se acortan al llegar al borde y reaparecen en el mismo sitio. [CÁLCULO] [Vértices y paneles](balon/paneles.json).
- **Libro.** Las tapas sobresalen del bloque de páginas. El borde de las hojas desaparece al girar hacia el lomo. El filete de la portada desaparece desde abajo y reaparece desde arriba. Los tres cantos de las páginas, las bandas del lomo y el filete son trazos de la mano sujetos a sus caras. [DECISIÓN DE DISEÑO] Elegí un libro por la diferencia clara entre lo que hay en cada lado. [Guion](libro/guion.json).

## Comprobaciones

[MEDIDO] Se compararon 24 vistas de la hoja y 190 dibujos de cámara por objeto. El peor error medio quedó dentro del límite de 2 % en cada vista. No hubo desacuerdos entre el recorte y el segundo cálculo en ninguna de las 4 908 487 muestras. Se repitió la cámara tras ambas vueltas y el error de regreso quedó dentro del límite de 1 %. 

| Objeto | Peor error medio de forma | Muestras de visibilidad | Mayor error de regreso | Datos por vista y por cuadro |
|---|---:|---:|---:|---|
| Taza | 0,335 % | 895 629 | 3,93 × 10⁻¹⁴ % | [Hoja](taza/vistas.json) · [Vuelta](taza/vuelta.json) |
| Balón | 0,211 % | 2 907 832 | 3,15 × 10⁻¹⁴ % | [Hoja](balon/vistas.json) · [Vuelta](balon/vuelta.json) |
| Libro | 0,4965 % | 1 105 026 | 3,40 × 10⁻¹⁴ % | [Hoja](libro/vistas.json) · [Vuelta](libro/vuelta.json) |

En la taza y el libro, el segundo cálculo proyecta las caras y compara su profundidad con la de cada punto. En el balón, comprueba que el rayo no alcance antes otro punto de la esfera. Cada MP4 tiene 232 cuadros a 12 dibujos por segundo, incluidos el inicio y la pausa final. Cada GIF dura 19,33 segundos. Se verificaron los PNG y se decodificaron los tres MP4 completos. Juez de naturalidad y revisión externa NO EJECUTADOS en T22.

## Menos repasos gruesos

[MEDIDO] En cuatro vistas de la taza con la misma geometría y semilla, reducir la probabilidad de repasar del 85 % al 15 % bajó de 251 a 187 los trazos y de 4 190 a 2 215 los píxeles oscuros situados a más de dos píxeles de la guía. El peor error medio pasó de 0,412 % a 0,327 %. A simple vista hay menos manchas en el asa y la base, aunque aún se ven pequeños repasos en el borde superior.

[DECISIÓN DE DISEÑO] Usé el 15 % en los tres objetos. La mano v15 c3 hizo los trazos en CPU, con el respaldo habitual del director en algunos tramos. El libro conserva algunos trazos dobles en el encuentro entre las tapas y las hojas. [Comparación en imágenes](taza/antes_despues_repasos.png) · [Mediciones](taza/comparacion_repasos.json).

## Cómo repetirlo

Desde la raíz del estudio, un comando por objeto. Los programas guardan las hojas, las tiras, los videos y los resultados por cuadro.

```powershell
python -B -I proyectos/02_trazo_natural/nivel_4_3d/objetos_reales/taza/examen.py
python -B -I proyectos/02_trazo_natural/nivel_4_3d/objetos_reales/balon/examen.py
python -B -I proyectos/02_trazo_natural/nivel_4_3d/objetos_reales/libro/examen.py
```
