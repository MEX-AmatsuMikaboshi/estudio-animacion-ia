# Cesta ventilada para ropa

Curver da **590 × 380 × 270 mm** y unos **40 L** para la Infinity Basket Dots (ref. 04755). Tomé esas medidas exteriores como referencia para la cesta del dibujo. [Catálogo Curver 2023, pp. 106–107 impresas, hoja 54 del PDF](https://global.curver.com/wp-content/uploads/2024/01/2023-CURVER-CATALOG-1.pdf#page=54).

[DECISIÓN DE DISEÑO] Dibujé la base más estrecha que la boca y redondeé las esquinas. Sobre eso van dos hileras de ranuras, una agarradera en cada extremo y un reborde de plástico. El guion fija el espesor de la pared en 5 mm.

Las tres alturas de la hoja permiten ver el pie, el canto interior y la profundidad. El giro pasa dos veces por todos los lados, a 22° y 50° de altura. Los huecos atraviesan la pared, así que al mirar de lado se pueden ver partes del interior a través de ellos. [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Giro](vuelta.mp4) · [Tira](tira.png) · [Resultado](RESULTADO.md).

Regeneración desde la raíz del estudio

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/cesta_ropa/guion.json
```
