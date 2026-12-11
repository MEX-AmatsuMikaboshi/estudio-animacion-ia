# Recámara en línea v2

[Imagen a 1080p](recamara.png) · [Video](recamara.mp4) · [Tira del video](tira.png) · [Medidas](medidas.json).

La cámara se desplaza despacio frente a la cama. La ventana tiene dos vidrios dibujados con el marco, el montante y unas marcas breves. Desde el primer cuadro se ve el colchón, el doblez de la sábana, el cajón entreabierto y una de las puertas del ropero ligeramente abierta. La silla está hacia el frente. La lámpara y el celular se apoyan en el buró. [Plano y posiciones](plano.json).

[DECISIÓN DE DISEÑO] Se engrosan los trazos que coinciden con la huella de cada objeto. Las juntas de piso y pared llevan una línea más fina. El grosor ayuda a distinguir los puntos de contacto. [Stan Prokopenko, *How to Draw with Line Weight*, sección «Light and Shadow»](https://www.proko.com/course-lesson/how-to-draw-with-line-weight).

| Prueba | Resultado |
|---|---|
| Apoyo | [MEDIDO] 0 mm de error en cama, buró, ropero y silla contra el piso, y en lámpara y celular contra el buró. |
| Separación | [MEDIDO] 24,50 mm como mínimo entre las cajas envolventes de objetos que no comparten apoyo, en lámpara/celular. El celular queda a 24,51 mm del borde más próximo del buró. |
| Pared | [MEDIDO] 39,31 mm detrás de la cama, 85,29 mm detrás del buró y 55,76 mm detrás del ropero. |
| Tinta de contacto | [MEDIDO] 253 trazos de contacto visibles en 32 dibujos. El máximo de grosor de cada trazo está entre 2,41 y 2,78 px. |
| Visibilidad | APROBADA. [MEDIDO] Cero desacuerdos en 8 408 353 comparaciones y los seis objetos visibles durante la toma. |
| Video | APROBADA. [MEDIDO] 64 cuadros a 1920 × 1080 y 24 fps, 32 pares idénticos y croma neutro. |
| Naturalidad del movimiento de la escena | NO EJECUTADA. |

Los cantos del colchón y las almohadas tienen siluetas suaves. El doblez de la sábana se lee por tres líneas y su propio espesor. La silla tapa parte del ropero en el plano general. Los giros del catálogo permiten revisar las hojas del ropero y el interior del cajón por separado. [Cama](../../catalogo_objetos/cama/ficha.md) · [Buró](../../catalogo_objetos/buro/ficha.md) · [Lámpara](../../catalogo_objetos/lampara_buro/ficha.md) · [Ropero](../../catalogo_objetos/ropero/ficha.md).

El museo documenta un dibujo humano del mismo tipo de interior, con cama, sillas y ventana. Es un boceto de tinta sobre papel de Vincent van Gogh y sirve como referencia de composición. La comparación numérica de los trazos del catálogo usa OpenSketch, que conserva el tiempo de cada trazo. Queda por encontrar una referencia digital del plano completo con ese dato. [*Sketch of The Bedroom*, Van Gogh Museum, Ámsterdam (Vincent van Gogh Foundation)](https://www.vangoghmuseum.nl/en/letters/collection/d0311V1970) · [Reproducción de dominio público](https://commons.wikimedia.org/wiki/File:Vincent_van_Gogh_-_Vincent%27s_Bedroom_in_Arles_-_Letter_Sketch_October_1888.jpg) · [OpenSketch](../../datos/opensketch/LEEME.md).

## Regeneración en CPU

```powershell
python -I -B proyectos/02_trazo_natural/nivel_9_fondos/recamara/generar.py
```
