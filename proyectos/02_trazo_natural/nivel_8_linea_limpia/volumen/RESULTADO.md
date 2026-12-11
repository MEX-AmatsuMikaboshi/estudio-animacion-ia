# T41 · Bordes redondeados y volumen en línea

[Antes y después de la taza, el grifo y el refrigerador](antes_y_despues.png) · [Video en línea](refrigerador_en_linea.mp4) · [Seis cuadros extraídos del MP4](tira_refrigerador.png).

La taza tiene un borde que se curva hacia adentro y un pie redondeado. En las dos vistas, una línea frontal fina y corta ayuda a ver cómo el labio cae hacia la pared. La silueta del modelo redondeado une la boca con los lados del cuerpo. La mano local ya entrenada dibuja las guías. [DECISIÓN DE DISEÑO] El modo de línea v2 cambia el peso de la tinta con la orientación de la pieza frente a una luz fija y con su tamaño en pantalla.

El grifo conserva las tres medidas de Delta. En el dibujo anterior el extremo del surtidor convergía en una punta y el pedestal era corto. La versión nueva dibuja un cabezal separado, con una cara terminal, y un pedestal más alto. El plano general nuevo muestra el grifo más cerca del centro y desde un punto de vista más lateral. La altura en pantalla cambia poco y la proyección horizontal del alcance aumenta. [Plano de Delta, p. 1](https://media.deltafaucet.com/SpecSheet/DSP-K-9178TLV-DST%20Rev%20D.pdf#page=1).

El refrigerador tiene dos repisas con canto de vidrio en la zona visible, dos cajones inferiores y tres anaqueles en la puerta. En la comparación se ven dos botellas, un cartón y la lámpara montada en el fondo. En la escena, tres trazos breves aparecen al encenderse. El último plano abre el encuadre para incluir la puerta y los cajones. La taza queda 40 mm más cerca del borde de su repisa que en T39 para que su silueta se separe del fondo. La hoja usa esa misma posición en ambos lados. [Referencias de dibujo y de los objetos](../../../../investigacion/14_trazo_natural/volumen_y_bordes/fuentes.md).

## Medidas

| Prueba | Resultado |
|---|---|
| Labio y pie de la taza | [MEDIDO] 2,40 mm de radio exterior, 2,00 mm de radio interior y 2,20 mm en el pie. Cuerpo y asa forman mallas cerradas con cero aristas sin pareja. |
| Cantos del mobiliario | [DECISIÓN DE DISEÑO] 7 mm en el tablero de la mesa, 4 mm en los frentes del mueble y los costados del refrigerador y 9 mm en las puertas del refrigerador. Radios de 2 mm en las repisas, 6 mm en el cuerpo de los cajones y 4 mm en el frente de los anaqueles. [SIN VERIFICAR] [DATO NO VERIFICADO] Los radios de las piezas comerciales. |
| Grifo físico | [MEDIDO] 378 mm de alto, 234 mm de alcance y 184 mm de despeje bajo el surtidor, en ambos modelos. La cara terminal nueva mide 30 mm de diámetro [DECISIÓN DE DISEÑO]. |
| Grifo en el plano general | [MEDIDO] Alto proyectado de 123,5 a 122,0 px. Alcance horizontal de 31,3 a 40,3 px. Campo horizontal de 56° a 45° con cambio de posición de cámara. |
| Grosor en la hoja | [MEDIDO] En el dibujo superior de la taza, antes de reducir la hoja, de 1,03–2,21 px a 0,20–4,43 px. El menor grosor corresponde a una punta afinada. |
| Visibilidad en la hoja | [MEDIDO] Cero desacuerdos en 399 841 comparaciones entre el método de rayos y el método de profundidad proyectada. |
| Video decodificado | [MEDIDO] 84 cuadros a 1920 × 1080 y 24 fps, con 42 pares idénticos y crominancia neutra en todos los cuadros. Cero desacuerdos en 28 606 778 comparaciones de visibilidad. |
| Apertura y apoyo | [MEDIDO] Cero milímetros de error de apoyo y 27,05 mm hasta el borde más próximo de la repisa. La taza queda oculta en todo el plano general, aparece en 8 dibujos del plano medio y se ve en los 15 dibujos del detalle. [CÁLCULO] Al menos 1,36 mm de holgura continua de la puerta entre las 305 posiciones comprobadas. |

[MEDIDO] En los cuatro arcos de detalle de la taza, las puntas de entrada y salida tienen respectivamente un 29 % y un 28 % del ancho de su zona central, en la mediana. En 3 246 trazos abiertos de silueta, arista y contorno de tres diseñadores de OpenSketch, las medianas de presión fueron 10 % y 14 % de la presión central. La presión de tableta y el grosor calculado son dos magnitudes distintas. La comparación sirve para revisar la dirección del afinado. El examen de naturalidad del movimiento quedó NO EJECUTADO. [Diagnóstico y muestra](diagnostico_humano.json) · [OpenSketch](https://repo-sam.inria.fr/d3/OpenSketch/).

## Regeneración en CPU

Desde la raíz del estudio, el primer comando genera las hojas y el video con sus medidas. El segundo mide la referencia humana disponible en el proyecto.

```powershell
python -I -B proyectos/02_trazo_natural/nivel_8_linea_limpia/volumen/demostracion.py
python -I -B proyectos/02_trazo_natural/nivel_8_linea_limpia/volumen/diagnostico_humano.py
```

Los datos de las pruebas están en los archivos de la [taza](medidas_taza.json), el [grifo](medidas_grifo.json), la [hoja de los tres objetos](medidas_hoja.json) y [la escena](medidas_escena.json).
