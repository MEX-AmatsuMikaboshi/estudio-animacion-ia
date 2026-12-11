# T52 · Cómo se empujan y se deforman las cosas

Tres pruebas en línea v2 y gris neutro, a 1920 × 1080, con dos cuadros por dibujo. Cada tira muestra ocho momentos. Las fuentes y las decisiones de dibujo están en [Contacto, pliegues y peso](FUENTES.md).

| Plano | Qué mirar | Archivos |
|---|---|---|
| Cama | El libro cae, se abre un grupo de pliegues alrededor y queda una depresión junto a sus cantos. El segundo plano acerca el celular al borde del colchón. Al tocar, salen dos marcas cortas. | [Video](cama/cama.mp4) · [Tira](cama/tira.png) · [Medidas](cama/medidas.json) |
| Cajón | El buró empieza cerrado. Al abrirlo aparecen el libro, el celular y la pluma. La pluma es la que más se recorre respecto al borde del cajón antes de detenerse. | [Video](cajon/cajon.mp4) · [Tira](cajon/tira.png) · [Medidas](cajon/medidas.json) |
| Mantel | La silla se acerca con el respaldo hacia la mesa. El dobladillo sube entre los postes y se recogen los pliegues. La silla se retira y el paño tarda un poco más en soltar la forma. | [Video](mantel/mantel.mp4) · [Tira](mantel/tira.png) · [Medidas](mantel/medidas.json) |

## Qué se midió

- **Cama.** [MEDIDO] En 771 instantes, cero cruces entre los objetos y sus respectivas superficies. El libro hundió la cobija y el colchón hasta **49 mm** y quedó **32 mm** abajo. El celular bajó hasta **9,5 mm** y quedó **7 mm** abajo. La comparación se hizo contra el punto más alto de todas las caras que podían caer bajo cada objeto. Las mallas de cobija y colchón coinciden en planta donde se superponen y conservan al menos 4 mm de separación vertical, el espesor elegido para el paño.
- **Cajón.** [MEDIDO] En 623 instantes, cero cruces entre los objetos, las paredes internas y el techo del buró. Cada objeto tocó la base y el margen lateral mínimo entre dos fue de **18,2 mm**. La apertura llegó a **235 mm**. Libro, celular y pluma se recorrieron hasta **39,0, 14,3 y 97,5 mm** dentro del cajón. Los tres quedaron quietos a más tardar a los **1,61 s**. La fricción se calculó sobre un solo eje, con coeficientes elegidos para la escena.
- **Mantel.** [MEDIDO] En 868 instantes, cero cruces con la mesa o la silla. Hubo contacto durante **188 muestras** y hasta **52 puntos** a la vez en la cara plana del respaldo. La tela retrocedió horizontalmente hasta **151,7 mm** y el dobladillo subió **54,7 mm**. A los 2,38 s quedaban **44,7 mm** de deformación aunque el respaldo ya se había separado. La diferencia final con la pose inicial fue **0 mm**.

- **Pruebas de geometría y video APROBADAS en el alcance anterior.** [MEDIDO] Los MP4 contienen 78, 64 y 88 cuadros a 24 fps, respectivamente. Se decodificaron todos en gris neutro y con pares idénticos. El cálculo de visibilidad dio 0 desacuerdos en 50 554 482 comparaciones. Revisé las tres tiras.

La depresión del colchón y la vuelta del mantel están animadas con poses y geometría de contacto. Las profundidades y el ritmo son [DECISIÓN DE DISEÑO]. La revisión visual comparó la lectura de los contactos y el peso entre poses. La evaluación del usuario sigue pendiente.

## Regenerar desde la raíz del estudio

Cada comando produce el video, la tira y las medidas del plano. El render usa la mano en CPU y procesa un lote de hasta 12 dibujos por vez.

```powershell
$p = 'proyectos/02_trazo_natural/nivel_13_interacciones'
python -I -B -X utf8 "$p/generar.py" cama
python -I -B -X utf8 "$p/generar.py" cajon
python -I -B -X utf8 "$p/generar.py" mantel
```
