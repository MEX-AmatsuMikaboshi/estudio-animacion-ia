# Lámpara de buró

La base redonda sostiene el vástago. La pantalla es una pieza hueca con aros superior e inferior, y el foco queda dentro. Tres varillas sencillas sostienen la pantalla. El guion permite cambiar alto y diámetros. [Guion](guion.json) · [Constructor](../muebles_recamara.py).

[CÁLCULO] El alto de referencia es 558,8 mm. La base tiene 152,4 mm de diámetro y la pantalla 228,6 mm, a partir de 22, 6 y 9 pulgadas. [Ficha de IKEA ÅRSTID 602.806.39](https://www.ikea.com/us/en/p/arstid-table-lamp-nickel-plated-white-60280639/).

[DECISIÓN DE DISEÑO] El perfil de la pantalla, su espesor de 4 mm, el foco y los soportes se simplificaron para las vistas de línea. [SIN VERIFICAR] [DATO NO VERIFICADO] Las cotas del perfil, foco y soportes del producto.

## Regeneración en CPU

El video da dos vueltas. La primera fila de la hoja mira por debajo de la pantalla para mostrar el borde interior. [Resultados](RESULTADO.md).

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/lampara_buro/guion.json
```
