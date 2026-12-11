# T78 · Lo que cae del pupitre

El pupitre se recorre hacia la izquierda y lo que está encima sale por el lado derecho. El libro baja casi recto, golpea por una esquina y se asienta. Al cuaderno se le levanta la tapa y quedan a la vista los renglones. Las dos hojas cambian de inclinación y planean hasta el piso.

[Video](pupitre.mp4) · [Tira de ocho cuadros](tira.png) · [Imagen](pupitre.png) · [Fuentes](FUENTES.md) · [Medidas](medidas.json).

| Prueba | Resultado |
|---|---|
| Apoyo y separación | **APROBADA.** [MEDIDO] En 1 350 instantes se comprobaron las envolventes de la geometría. Hubo cero cruces con el piso, con el pupitre o entre los cuatro objetos. La menor separación entre objetos por al menos un eje fue de 21,45 mm. |
| Diferencia de movimiento | **APROBADA.** [MEDIDO] El libro toca el piso a 1,22 s, el cuaderno a 1,45 s y las hojas a 3,69 y 4,34 s. El cuaderno abre hasta 169°. El pupitre recorre 134 mm. |
| Encuadre y video | **APROBADA.** [MEDIDO] 5,67 s a 1920 × 1080, 136 cuadros a 24 fps y gris neutro. La acción tiene al menos 34,98 px de margen en el encuadre. Las 10 379 440 comprobaciones de visibilidad coincidieron. |

En la tira final, el libro se reconoce por el canto grueso de las páginas. El cuaderno muestra el interior al volcar. Cuando los dos están en reposo, las hojas siguen arriba, cada una con una curvatura distinta. En el último cuadro se ven sus bordes sobre el suelo y las juntas terminan contra ellos.

[CÁLCULO] El libro cae 0,39 s desde que deja el tablero. [DECISIÓN DE DISEÑO] Se eligió un rebote bajo y un pequeño giro al contacto. La tapa del cuaderno gira alrededor del lomo. El descenso de las hojas usa poses de vaivén con flexión y deriva. Los tiempos y ángulos describen el movimiento dibujado. [Caída y rebote en el nivel 5](../../nivel_5_movimiento/pelota_rebota/criterio.md) · [Fuentes sobre el papel](FUENTES.md).

Desde la raíz del estudio, este comando regenera las imágenes, el video y las medidas en CPU.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/pupitre/generar.py
```
