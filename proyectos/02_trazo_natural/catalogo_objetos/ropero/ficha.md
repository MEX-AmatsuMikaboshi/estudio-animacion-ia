# Ropero de dos puertas

La carcasa lleva dos costados, dorso, cubierta, base, entrepaño y barra. Cada puerta tiene su propio eje y su tirador la acompaña al girar. `aperturas_grados` admite una pareja entre 0 y 86 grados. La hoja se dibuja a 28° y 57° para dejar ver el interior. [Guion](guion.json) · [Constructor](../muebles_recamara.py).

[CÁLCULO] Las medidas exteriores de referencia son 781,050 mm de ancho, 498,475 mm de fondo y 1 898,65 mm de alto. Corresponden a 30¾ × 19⅝ × 74¾ pulgadas. [Ficha de IKEA BRIMNES 305.747.99](https://www.ikea.com/us/en/p/brimnes-wardrobe-with-2-doors-white-30574799/).

[DECISIÓN DE DISEÑO] Las hojas de 18 mm, los ejes y los radios de 3 a 6 mm del cuerpo son decisiones del dibujo. [SIN VERIFICAR] [DATO NO VERIFICADO] Las cotas equivalentes del producto. La comprobación del giro usa los volúmenes de dibujo y mide la holgura entre hojas y frente a la carcasa.

## Regeneración en CPU

El video empieza con las puertas en las posiciones del guion y da dos vueltas. Cambiar los ángulos permite dibujar el ropero cerrado o más abierto. [Resultados](RESULTADO.md).

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/ropero/guion.json
```
