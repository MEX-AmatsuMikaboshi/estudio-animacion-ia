# T49 · Distintos tipos de tela

[Cinco telas sobre la misma silla](cinco_telas.png) · [Felpa en el baño, 1920 × 1080](felpa_bano.png) · [Criterio y referencias](criterio.md)

T51 añadió una versión con las arrugas del algodón y los brillos del satén más diferenciados. [Lámina corregida con antes y después](algodon_saten/cinco_telas_corregidas.png) · [Medidas de la comparación](algodon_saten/RESULTADO.md).

Sobre el mismo respaldo, la mezclilla muestra una orilla doble y pespuntes. El algodón tiene una sola costura discreta cerca del borde. El satén tiene pliegues largos, un borde más ondulado y líneas finas que sugieren el brillo. La felpa combina una orilla gruesa con grupos de bucles. El tejido de punto baja más y se distingue por el remate acanalado. En el baño se leen la banda y el dobladillo de la toalla en el plano general. El algodón y el satén siguen siendo los más parecidos a primera vista.

## Medidas de la pose final

La caída se mide desde la parte alta del apoyo hasta el punto más bajo del borde delantero. La onda es la diferencia de profundidad entre el punto más cercano y el más alejado de ese borde. El estiramiento p95 es el valor que queda por encima del 95 % de los tramos medidos de la red y permite comparar las poses.

| Paño | Caída [MEDIDO] | Onda [MEDIDO] | Estiramiento p95 [MEDIDO] | Muestras de visibilidad [MEDIDO] |
|---|---:|---:|---:|---:|
| [Mezclilla](mezclilla.json) | 354,35 mm | 36,77 mm | 6,84 % | 38 039 |
| [Algodón de sábana](algodon.json) | 365,86 mm | 24,63 mm | 8,63 % | 37 791 |
| [Satén de seda](saten.json) | 372,04 mm | 45,75 mm | 12,54 % | 36 315 |
| [Felpa de toalla](felpa.json) | 361,22 mm | 40,44 mm | 7,73 % | 38 591 |
| [Tejido de punto](punto.json) | 397,93 mm | 40,86 mm | 20,99 % | 43 849 |
| [Felpa en el baño](felpa_bano.json) | 370,11 mm | 40,88 mm | 7,38 % | 100 043 |

## Comprobaciones

- **Contacto y visibilidad**, APROBADA para la pose final. [MEDIDO] Cada paño tiene 1 300 nodos y 2 448 caras. Hubo cero cruces propios o con sólidos en el recorte de las caras y una holgura muestreada mínima de 1,20 mm respecto del travesaño y del toallero. Hubo cero desacuerdos de visibilidad en 294 628 muestras, y las seis imágenes contienen sólo grises neutros. Las cinco vistas de silla tienen la misma cámara y el mismo tamaño.
- **Identificación a ciegas y calibración física**, NO EJECUTADAS. Los ajustes de flexión, tensión y entintado son decisiones de diseño. El tejido de punto se alargó más en esta red, con picos de deformación local del 77,99 %. Los porcentajes describen el modelo. La detección de cruces se hizo en las poses asentadas.
- **Repetibilidad**, APROBADA. Una corrida completa produjo de nuevo los siete PNG y seis JSON con archivos idénticos. Las pruebas anteriores de tela fina y gruesa sobre la mesa de T45 reprodujeron sus medidas guardadas con los ajustes predeterminados del simulador.

## Regeneración

Desde la raíz del estudio, en CPU. Un solo proceso genera las cinco imágenes, sus medidas, la lámina y la escena del baño.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_11_materiales/telas_2/generar.py
```
