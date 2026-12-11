# El borrador cae y suelta gis

El borrador se desliza, vuelca sobre el borde de la repisa y gira en el aire. Toca el piso, rebota, se desliza unos centímetros y queda apoyado. La nube se abre en trazos cortos desde el primer golpe. Los penachos se separan y se acortan al disiparse, siguiendo la forma de construir las volutas de T53. [Video](borrador_gis.mp4) · [Tira](tira.png) · [Medidas](medidas.json) · [Volutas de T53](../escenas.py).

| Prueba | Resultado |
|---|---|
| Apoyo y choques | APROBADA. [MEDIDO] 725 instantes sin penetración con el piso o la repisa. |
| Caída y rebote | APROBADA. [MEDIDO] Primer golpe a 1,233 s y rebote máximo de 66,6 mm. |
| Polvo sobre el piso | APROBADA. [MEDIDO] El punto más bajo de los trazos del polvo quedó a 6,1 mm del suelo. |
| Video | APROBADA. [MEDIDO] 74 cuadros a 24 fps, en 37 pares idénticos y con gris neutro. Se ven 12 dibujos con polvo y se comprobó la visibilidad en 2 726 148 muestras sin desacuerdos. |

[DECISIÓN DE DISEÑO] El rebote usa un coeficiente de restitución de 0,25 y el polvo dura hasta 1,0 s desde el golpe. La comprobación mide esta animación. El coeficiente del borrador real está [SIN VERIFICAR] [DATO NO VERIFICADO].

Desde la raíz del estudio ejecuta este comando.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_14_efectos/gis/generar.py
```
