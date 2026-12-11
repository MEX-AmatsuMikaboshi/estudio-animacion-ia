# T37 · Baño panorámico en línea limpia

[Imagen de 1920 × 1080](bano.png) · [Plano en movimiento](bano.mp4) · [Ocho dibujos](tira.png)

[DECISIÓN DE DISEÑO] Plano en **línea limpia a color**. La tinta usa el caño pulido de T36. El encuadre 16:9 amplía la pared y el piso proyectados desde la misma cámara. En la tira se ve cómo cambian las fugas de los azulejos a medida que la cámara se acerca al frente. El espejo, la cubierta y el mueble entero se mantienen en cuadro. La rejilla del lavabo queda oculta por el canto de la taza en el plano general.

| Prueba | Resultado |
|---|---|
| Formato | **APROBADA.** [MEDIDO] 64 cuadros decodificados de 1920 × 1080 a 24 cuadros/s, a partir de 32 dibujos. |
| Apoyo y visibilidad | **APROBADA.** [MEDIDO] 0 mm de error de apoyo a la precisión del informe, 32,2 mm de separación mínima entre taza y mueble y cero desacuerdos en 3 873 524 comprobaciones de visibilidad. |
| Sombras de contacto | **APROBADA.** [MEDIDO] En los 32 dibujos hay zonas visibles de cubierta con sombra del vaso, del tubo de pasta y del cepillo. El oscurecimiento máximo de cada sombra en su dibujo más tenue fue de 27,95, 33,97 y 25,14 niveles RGB, respectivamente, en la capa de color antes de la tinta y la compresión. |

El vaso y la pasta oscurecen la cubierta junto a sus bases. La sombra del cepillo sigue el mango y se concentra donde el cepillo toca la superficie.

Desde la raíz del estudio, en CPU:

```powershell
python -I -B proyectos/02_trazo_natural/nivel_9_fondos/bano/generar.py --panoramico
```

[Medidas por dibujo](medidas.json) · [Plano de cámara y apoyos](../plano.json) · [Informe inicial](../RESULTADO.md)
