# T74 · La tiendita de la esquina

[Fondo de la tienda](tiendita.png) · [Video de la lata](lata.mp4) · [Tira de ocho cuadros](tira.png) · [Puerta y botella en grande](vidrio.png).

## El dibujo

La puerta tiene un doble canto y tres rayas cortas de reflejo. Por el centro se ven las cuatro repisas y los envases en profundidad. En la botella, el hueco del hombro sugiere el brillo y las curvas de la base dejan ver su espesor. Las rayas suaves de la puerta se leen mejor en la lámina que en la tira del video. El ejercicio representa el vidrio por el canto, el reflejo y la transparencia. La refracción queda como prueba futura.

La lata empieza recostada, pasa el borde del anaquel y cae. El plano cercano deja ver cómo cambia de orientación la anilla durante la caída y mientras rueda. El segundo rebote es breve. Al final, la lata toca el costado del mostrador y queda quieta. [DECISIÓN DE DISEÑO] Se eligieron dos encuadres, un corte al comenzar la rodada y una pausa después del contacto.

## Pruebas técnicas

| Prueba | Resultado |
|---|---|
| Formato y gris neutro | **APROBADA.** [MEDIDO] 3,75 s, 1920 × 1080 y 90 cuadros a 24 fps. Cada uno de los 45 dibujos se expone dos veces. |
| Tapado de trazos | **APROBADA.** [MEDIDO] 2 670 980 comprobaciones sin desacuerdos. El fondo registró 112 fragmentos de guías de repisas y envases al interior del refrigerador. |
| Caída y apoyo | **APROBADA.** [MEDIDO] 1417 instantes, sin cruces. [CÁLCULO] Caída de 734,64 mm desde el punto en que deja el borde. |
| Rebotes y rodadura | **APROBADA.** [CÁLCULO] Primer rebote de 76 mm, segundo de 16 mm y recorrido final de 218,4 mm sobre el piso. [MEDIDO] Error de apoyo y giro del cilindro ideal menor de 0,001 mm. Diferencia máxima de la malla dibujada respecto al apoyo ideal de 0,107 mm. |
| Catálogo | **APROBADA.** [MEDIDO] Seis entradas, 144 vistas en sus hojas y 3 639 509 comprobaciones sin desacuerdos. Cambiar el ancho de cada guion modifica el dibujo correspondiente. |

El fondo, las fichas y la acción se presentan para revisión del usuario. [Fuentes](FUENTES.md) · [Datos de la escena](medidas.json) · [Catálogo](../../catalogo_objetos/INDICE.md) · [Verificación de fichas](../../catalogo_objetos/verificacion.json).

Para regenerar el fondo, la lámina de vidrio, el MP4 y su tira desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/nivel_10_escenas/tiendita/generar.py
```
