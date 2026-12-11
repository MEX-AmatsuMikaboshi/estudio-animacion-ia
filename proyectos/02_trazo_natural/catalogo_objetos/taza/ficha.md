# Taza hueca

Taza vacía con cuerpo cilíndrico, labio circular grueso y un asa de tubo redondo. El modelo conserva el hueco, el fondo y el asa al cambiar de vista. [Guion editable](guion.json) · [Hoja de vistas](hoja_vistas.png) · [Vuelta](vuelta.mp4) · [Tira del giro](tira.png).

## Medidas

IKEA México publica dos ejemplos de 30 cl. La PIGGÅL mide 7 cm de alto y 9 cm de diámetro. La GLADELIG mide 9 cm de alto y su diámetro figura en el apartado de embalaje. Las fichas permiten ubicar el tamaño del dibujo entre ejemplos de uso cotidiano. [PIGGÅL, artículo 505.618.28](https://www.ikea.com/mx/es/p/piggal-taza-blanco-verde-50561828/) · [GLADELIG, artículo 805.814.91](https://www.ikea.com/mx/es/p/gladelig-taza-azul-30-cl-80581491/).

[DECISIÓN DE DISEÑO] Las medidas de este modelo conservan las proporciones de la taza de T22 a una escala de 80 mm por unidad de aquel ejercicio. Se eligió esa escala para que el hueco quedara cerca de los 30 cl de los ejemplos. [Construcción de T22](../../nivel_4_3d/objetos_reales/taza/geometria.py).

| Parte | Medida del modelo |
|---|---|
| Cuerpo | 72 mm de alto y 88 mm de diámetro exterior. |
| Boca y pared | 76 mm de diámetro interior y 6 mm de espesor de pared. |
| Fondo | 6,4 mm de espesor. El hueco tiene 65,6 mm de profundidad. |
| Asa | Semielipse de radios 30,4 × 21,6 mm. El tubo mide 9,12 mm de diámetro y su eje se une al cuerpo a 15,2 y 58,4 mm de la base. |

[CÁLCULO] El hueco cilíndrico tiene unos 298 ml hasta el labio. [SIN VERIFICAR] [DATO NO VERIFICADO] El espesor de pared y fondo y las medidas del asa en las tazas comerciales citadas. [Cálculo del modelo](modelo.py).

## Orden de construcción

1. Ubicar la base y la boca con dos círculos del mismo radio. En perspectiva se dibujan como elipses. Trazar los lados que tocan el contorno de ambas.
2. Añadir el círculo interior de la boca y bajar la pared interna al nivel del fondo. La pared cercana tapa parte del hueco cuando se mira de lado.
3. Dar grosor al asa alrededor de su semielipse. Fijar sus dos puntas dentro de la pared y girar o mirar desde arriba para comprobar los anclajes.
4. Calcular qué líneas quedan a la vista. Pasar esas guías al director v6 para que ordene el trazo y la mano dibuje el contorno. [Método de T22](../../nivel_4_3d/objetos_reales/taza/criterio.md).

## Pruebas y regeneración

Consulta las pruebas de forma, visibilidad y naturalidad, con su alcance y los resultados del juez. [Resultado técnico](RESULTADO.md).

Desde la raíz del estudio, este comando genera el PNG, el MP4 y el examen en CPU. Para crear una variante, haz una copia de `guion.json`, cambia sus medidas en milímetros y pasa esa copia y una carpeta de salida aparte al comando. Los anclajes del asa deben seguir dentro de la pared y el semieje horizontal debe dejar que el asa sobresalga. `--solo-hoja` permite revisar rápido las 24 vistas de una variante.

```powershell
$p = 'proyectos/02_trazo_natural/catalogo_objetos/taza'
python -B -I "$p/generar.py" "$p/guion.json" --salida $p
```
