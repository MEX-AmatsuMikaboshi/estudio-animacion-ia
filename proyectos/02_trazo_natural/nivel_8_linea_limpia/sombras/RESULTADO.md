# T67 · Líneas de sombra sin color

[Lámina de antes y después](antes_y_despues.png) · [Fuentes de producción](FUENTES.md) · [Mediciones](medidas.json)

En la taza, la marca corta la pared exterior desde debajo del labio hacia el pie. La sombra queda del lado del asa. En la silla, las marcas nacen de las patas y se abren sobre el piso. En la sala se ve sobre todo el tramo que sale de debajo de la mesa y sigue por la alfombra. Parte de la sombra del sofá queda tapada por los muebles.

[DECISIÓN DE DISEÑO] La dirección indica una luz fija desde arriba, a la izquierda y desde el fondo de la sala. Los trazos grises discontinuos se dibujan en una pasada aparte con la mano en CPU. La comparación conserva el mismo encuadre y el dibujo base. La sala aplica el mismo procedimiento a las guías del fondo.

[CÁLCULO] Para la taza, el límite aparece donde la luz queda de canto sobre la pared curva. Para la silla y la sala, se proyectan las piezas en la dirección de la luz y se dibuja el borde de la unión de sus proyecciones. Se usan envolventes convexas por pieza y dos planos receptores, piso y cara superior de la alfombra. Los trazos ocultos se quitan con la misma comprobación de visibilidad que usa la línea principal.

| Prueba | Estado | Alcance |
|---|---|---|
| Límite y proyección | APROBADA | [MEDIDO] Error normalizado de la taza de hasta 1,1 × 10⁻¹⁶. Desviación máxima del plano receptor inferior a 1,1 × 10⁻¹³ mm. |
| Visibilidad | APROBADA | [MEDIDO] 13 101 comparaciones por rayo y por proyección, con cero desacuerdos. |
| Lámina en gris | APROBADA | [MEDIDO] 157 marcas entintadas entre los tres ejemplos. Se verificaron canales grises e invariancia de los píxeles negros. |
| Lectura por una persona | NO EJECUTADA | Codex abrió la lámina final. El contraste de la sala es más tenue que el de los objetos aislados. Queda para revisión del usuario. |

La prueba cubre la pared exterior de la taza y las sombras de los muebles seleccionados sobre el piso y la parte plana de la alfombra. Los huecos pequeños de las proyecciones y las zonas donde la línea de sombra coincide con una junta del piso son los puntos de revisión.

## Regeneración

Desde la raíz del estudio, en CPU.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_8_linea_limpia/sombras/generar.py
```
