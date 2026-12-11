# T30 · La taza que se cae de la mesa

Fijado el 1 de diciembre de 2026 antes de calcular poses o dibujar. Todas las pruebas están **NO EJECUTADAS**.

## Escena y movimiento

[DECISIÓN DE DISEÑO] Reusar el tablero, las cuatro patas y el libro de T24. Reusar la taza hueca de T22 con el asa rígida y reducir todo su tamaño a 0,30 del original para esta escena. La taza empieza de pie sobre el tablero, junto al libro, y se desliza hacia el borde de `+X`. Al perder el apoyo cae y gira, rebota una vez en el piso, rueda apoyada sobre el costado y se queda quieta. La taza se conserva entera durante el ejercicio. [Guion de T24](../../nivel_4_3d/escena_permanencia/mesa.json) · [Geometría hueca de T22](../../nivel_4_3d/objetos_reales/taza/geometria.py)

[DECISIÓN DE DISEÑO] El piso es `y = 0`. Una unidad de la escena representa 0,5 m y se usa `g = 19,61330 unidades/s²`, a partir de la gravedad estándar. Desde que pierde el apoyo hasta el primer impacto, el centro de giro sigue `y(t) = y₀ + v₀t − g·t²/2`. El instante de impacto se obtiene con el primer punto de la taza que llega al piso a medida que gira. El rebote reduce la rapidez vertical y termina en un apoyo continuo. En el tramo de rodamiento sobre la pared cilíndrica, la taza avanza `r·Δθ` sobre el piso, con `Δθ` en radianes. [CÁLCULO] [Gravedad estándar, NIST](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b9)

[DECISIÓN DE DISEÑO] Dibujar primero la toma fija y después la cámara que gira, ambas a 24 cuadros por segundo y en dos. Usar las mismas poses 3D en ambas tomas. Mostrar el deslizamiento, el último apoyo en el tablero, el primer golpe, el punto alto del rebote y el asentamiento en una tira. Durante la secuencia tiene que leerse cuándo el asa queda visible, cuándo se esconde y cuándo vuelve.

## Examen previo a la entrega

| Prueba | Condición |
|---|---|
| Forma | Comparar la tinta visible con el contorno calculado de la misma pose. Error medio de forma de la taza ≤ 2 % de su diámetro exterior proyectado en cada dibujo en que tenga contorno visible. Mantener fijos los puntos de unión del asa respecto al cuerpo en todas las poses. |
| Apoyos y cruces | Comprobar el cuerpo y el asa contra el piso, el tablero y las patas, y contra el libro si coinciden en el espacio. Se admite contacto con un margen de `10⁻⁶` unidades. Comprobar triángulos contra los sólidos, además de los vértices contra el piso, en los dibujos y entre los dibujos cercanos al borde y al golpe. Tras el último apoyo en el tablero hay un golpe, un tramo en el aire y un apoyo continuo de lado hasta el reposo. |
| Tiempo de caída | Con una referencia independiente que integre la caída y detecte el primer contacto, el error del centro debe ser ≤ 2 % del diámetro exterior real durante el vuelo. La pose de golpe debe aparecer a una distancia de menos de una exposición de dos cuadros del contacto continuo. Guardar ambos tiempos y el error de posición. |
| Visibilidad | Comparar la oclusión de las guías y de la tinta con un cálculo independiente de profundidad, como en T24. Cero desacuerdos en las muestras con un margen de profundidad predefinido de `10⁻⁶` unidades. Contar las muestras excluidas por empate. Guardar por cuadro qué parte del asa y del interior quedó a la vista, con ejemplos de aparecer, ocultarse y volver a aparecer. |
| Exposición | Verificar con la decodificación que los cuadros tengan tiempos consecutivos, 24 cuadros por segundo y parejas idénticas. Registrar en la tira los cuadros seleccionados y sus tiempos. |

La entrega requiere los dos MP4, la tira de cuadros y `RESULTADO.md` con los datos de las pruebas.
