# Cama con colchón, almohadas y sábana

El guion construye una base sobre cuatro patas, una cabecera, un colchón redondeado, dos almohadas y una sábana con el doblez visible. Se pueden cambiar las medidas del colchón, la altura de su apoyo y el tamaño de las almohadas. [Guion](guion.json) · [Constructor](../muebles_recamara.py).

| Medida | Referencia y uso |
|---|---|
| Base de 1 679,575 × 2 111,375 mm y cabecera de 1 000,125 mm de alto | [CÁLCULO] Conversión de 66⅛ × 83⅛ y 39⅜ pulgadas. |
| Colchón de 1 520,825 × 2 019,30 mm | [CÁLCULO] Conversión de 59⅞ × 79½ pulgadas. |
| Colchón de 200 mm de grosor, apoyo a 370 mm y almohadas de 655 × 462 × 126 mm | [DECISIÓN DE DISEÑO] Radios de 31 mm en el colchón y 48 mm en las almohadas. [SIN VERIFICAR] [DATO NO VERIFICADO] Las medidas del fabricante para estas partes. |
| Sábana de 47 mm de grosor en el extremo inferior de la cama | [DECISIÓN DE DISEÑO] Volumen sencillo con radio de 19 mm, doblez y dos líneas cortas de pliegue. |

Las dimensiones de referencia corresponden a una cama queen concreta. [Ficha de IKEA MALM 902.494.83](https://www.ikea.com/us/en/p/malm-bed-frame-white-90249483/).

## Regeneración en CPU

El video parte de la línea terminada y da una vuelta a la altura media y otra desde arriba. La hoja incluye las vistas desde abajo. El examen registra apoyos, forma, visibilidad y el diagnóstico de los trazos de la mano. [Resultados](RESULTADO.md).

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/cama/guion.json
```
