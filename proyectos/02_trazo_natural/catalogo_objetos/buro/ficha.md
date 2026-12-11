# Buró con cajón corredizo

Dos costados sostienen la cubierta. Una repisa baja deja un espacio abierto. El cajón se dibuja como una bandeja hueca con tirador y se traslada en línea recta. `apertura_cajon_mm` gobierna el recorrido. La hoja muestra 142 mm de apertura y la recámara usa 78 mm. [Guion](guion.json) · [Constructor](../muebles_recamara.py).

[CÁLCULO] El volumen exterior de referencia es de 400,050 mm de ancho, 479,425 mm de fondo y 530,225 mm de alto, a partir de 15¾ × 18⅞ × 20⅞ pulgadas. [Ficha de IKEA STORKLINTA 305.611.55](https://www.ikea.com/us/en/p/storklinta-nightstand-white-with-1-drawer-30561155/).

[DECISIÓN DE DISEÑO] El cajón admite de 0 a 240 mm de salida en este modelo. Cada variante debe conservar el solape con el cuerpo. Las cotas interiores, las holguras y los radios de 3 a 6 mm se eligieron para el dibujo. [SIN VERIFICAR] [DATO NO VERIFICADO] Las cotas equivalentes del cajón comercial.

## Regeneración en CPU

El video empieza con el cajón en la posición del guion y recorre dos alturas. El verificador cambia la apertura y comprueba que el dibujo responda. [Resultados](RESULTADO.md).

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/buro/guion.json
```
