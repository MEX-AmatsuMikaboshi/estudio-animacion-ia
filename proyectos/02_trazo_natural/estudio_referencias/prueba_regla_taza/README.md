# Prueba E-01: ¿una regla de dibujos profesionales sirve en una taza nuestra?

Fecha: 2026-12-08. Lo hizo Claude, solo con el procesador. Lo que se esperaba antes de dibujar está en `ESPERADO.md`.

**Abrir primero:** `lamina_prueba_regla.png`. Mira la columna **"de lado · 20°"** y compara la boca de la taza en las filas 1, 2 y 5.

## Qué se hizo
- Taza nueva, `taza_nuestra.json`: cónica (boca de 90 mm y base de 70 mm), 86 mm de alto, pared de 8 mm y asa baja y corta. [DECISIÓN DE DISEÑO]
- Se hicieron 5 versiones con el mismo modelo y las mismas cámaras: sin reglas, solo la banda, solo la unión, las dos y una más, "las dos, con la banda medida en la vista". Se agregó la quinta porque la banda falló (abajo).
- Hay 6 vistas: de lado y con el asa hacia la cámara, cada una a 0°, 20° y 45°. Ninguna se retocó a mano.
- Las medidas están en `medidas.json` y los dibujos sueltos en `vistas/`.

## Resultados (medidos)

| Versión | Banda: frente entre lado, a 20° | Banda a 45° | Puntas del asa en el aire (asa a la cámara) |
|---|---|---|---|
| Sin reglas | 0.44 (frente muy delgado) | 0.83 | 4 en cada altura |
| Solo banda (fórmula de Arrietty) | **1.43** (se pasa: el frente queda más ancho que los lados) | 1.05 | 3 o 4 |
| Solo unión | 0.44 | 0.83 | **0** |
| Las dos | 1.43 | 1.05 | 0 |
| Las dos, banda medida en la vista | **0.66** (la meta es 0.65) | 1.00 | 0 |

## Qué quiere decir, en palabras sencillas
1. **La unión del asa sí se puede reutilizar.** En las 3 alturas pasa de 4 puntas en el aire a 0. De lado no cambia nada, como se esperaba.
2. **La banda del labio, tal como estaba programada, no se puede reutilizar.** La fórmula se ajustó con las tazas de Arrietty (pared de 10.8 mm y cámara de 18 a 20°). En nuestra taza aplasta de más: la banda de enfrente queda 1.4 veces más ancha que la de los lados, cuando debería medir 0.65.
   - **Por qué:** el ojo queda casi a la altura de la boca (unos 12° sobre el borde) y la fórmula se sale de su rango. Además, en el dibujo las líneas de los lados no caen donde dice el modelo 3D.
3. **La regla en sí sí sirve, si se mide en el dibujo.** Si en cada vista se busca cuánto aplastar midiendo el dibujo terminado (la banda de enfrente igual a 0.65 de la de los lados), se llega a 0.66 en el primer intento útil. En esta taza casi no hace falta aplastar: entre 0.96 y 0.98.
4. **A 0° no cambia nada,** porque no se ve la boca. **A 45° tampoco hace falta la regla:** la banda ya sale pareja. Las dos cosas se esperaban.

## Límites honestos
- **Las demás líneas sí se mueven un poco.** Al encender una regla, la mano dibuja con otra secuencia de temblor, así que las líneas que no son de la regla se mueven de 1 a 2 px en promedio (mediana: 1.9 px con la banda y 0.8 px con la unión). El modelo y las cámaras son idénticos; es el pulso de la mano.
- La regla de la banda sale de **dos tazas de una sola película**. La prueba dice que se puede reutilizar si se mide en el dibujo, no que todos los profesionales lo hagan así.
- La medida de la banda la hace un programa que busca tinta a lo largo de una línea (`medir_banda`). No la revisó una persona.
- La última palabra la tiene el usuario al ver la lámina.

## Cuándo reutilizar cada regla
- **Unión del asa:** siempre que una pieza tubular salga de un cuerpo (asas, picos de tetera, brazos de lámpara).
- **Banda del labio:** en objetos con boca y pared gruesa, con la cámara entre unos 10° y 40° sobre la boca. Hay que medirla en el dibujo, no con la fórmula fija.
- **Hecho el 2026-12-08 con el visto bueno del usuario:** el catálogo ya usa la banda medida en el dibujo (`catalogo_objetos/banda_medida.py`, `banda_pareja` = 2) en `taza_labio_grueso` y `taza_asa_d`. Allí se calibra una vez por altura con el asa de lado, porque el asa tapa la medida cuando mira a la cámara.

## Cómo repetir
Desde la raíz del estudio, solo con el procesador (tarda unos 2 minutos):

`python -B -X utf8 proyectos/02_trazo_natural/estudio_referencias/prueba_regla_taza/probar.py`

El único cambio fuera de esta carpeta es el interruptor `union_asa` en `catalogo_objetos/referencias_estudiadas.py`. Viene encendido por omisión, así que el catálogo sale igual.
