# T30 · La taza que se cae de la mesa

La taza se desliza junto al libro, se inclina sobre el borde, cae, rebota una vez y termina de lado. Las dos tomas usan las mismas poses y el trazo de la mano v15 c3 con el director v6 en CPU.

- [Video con cámara fija](fija.mp4) · [Tira de ocho cuadros](tira_fija.png). La taza queda a la vista durante la caída y el golpe.
- [Video con cámara girando](orbita.mp4) · [Tira de ocho cuadros](tira_orbita.png). El tablero oculta la taza en plena caída. Al girar la cámara se vuelve a ver la boca, y más adelante aparece el fondo interior.

## Examen

| Prueba | Estado y resultado |
|---|---|
| Apoyos y cruces | **APROBADA.** [MEDIDO] 4 018 instantes separados por hasta 0,834 ms. Se comprobaron 19 296 triángulos candidatos contra el tablero, sin cruces. La taza tampoco penetró las patas, el libro ni el piso, con un margen de 10⁻⁶ unidades. El error máximo en el apoyo del borde fue 2,22 × 10⁻¹⁶ unidades. |
| Caída y rebote | **APROBADA.** [CÁLCULO] La taza pierde el apoyo a 1,500 s, golpea el piso a 1,823 s y se apoya de lado a 1,993 s. [MEDIDO] La referencia independiente reprodujo el centro con un error de 2,91 × 10⁻⁹ diámetros. El dibujo 44 pone el golpe a 10,60 ms del contacto continuo. La separación máxima del piso durante el rebote fue 0,0707 unidades, alrededor de 3,54 cm a la escala de la escena. |
| Forma y uniones | **APROBADA.** [MEDIDO] El mayor error medio entre el centro de la tinta visible y su guía fue 0,276 % del diámetro en la toma fija y 0,301 % en la toma con giro. La tolerancia era 2 %. Las uniones del asa conservaron su distancia con un error de hasta 2,78 × 10⁻¹⁶ unidades. |
| Visibilidad | **APROBADA.** [MEDIDO] Cero desacuerdos entre rayos 3D y profundidad proyectada en 6 345 898 comparaciones de guías y tinta. Se apartaron 300 148 empates por profundidad en ambas tomas, con margen de 10⁻⁶ unidades. Las guías se examinaron contra su propia pieza y las demás. La tinta conserva el grosor en su propia pieza y se comprueba contra las demás y contra los extremos recortados de su guía. |
| Exposición de los dibujos | **APROBADA.** [MEDIDO] Cada MP4 decodifica 82 cuadros consecutivos a 24 por segundo, 41 pares idénticos y una duración de aproximadamente 3,42 s. Las dos tomas comparten las 41 poses 3D. |

En la toma con giro, el asa aparece en el dibujo 12, queda completamente oculta en el 42 y regresa en el 44. El interior queda oculto del dibujo 34 al 50 y vuelve en el 52. Los intervalos coinciden en la geometría y en la tinta. En los recortes ampliados de ambas tiras se ven algunos puntitos en el borde de la base, sobre todo al verse de lado. [Detalle por cuadro de la cámara fija](examen_fija.json) · [Detalle por cuadro de la cámara girando](examen_orbita.json) · [Comprobación conjunta](entrega.json).

## Naturalidad del trazo

[MEDIDO] La medida de naturalidad fue **84,4/100 en fija** y **85,3/100 con giro**. El grupo humano de control de OpenSketch obtuvo **86,3/100**. Se compararon 12 rasgos del movimiento del lápiz y se contó una sola vez cada vista idéntica. La mano aprendida hizo los 3 835 trazos de la taza de las dos tomas. [Resultados por rasgo](naturalidad.json) · [Fuente de OpenSketch](../../datos/opensketch/LEEME.md).

En la hoja a ciegas acerté el origen de 12 de 24 trazos. Emparejé las curvas por su forma y les di la misma orientación, escala y tinta. La prueba visual corresponde a estos trazos aislados. Los trazos humanos son de la categoría *cup* de Quick, Draw! de Google Creative Lab, con licencia CC BY 4.0. [Hoja a ciegas](hoja_a_ciegas.png) · [Clave](clave.json) · [Mis respuestas](juicio_visual.json) · [Fuente de Quick, Draw!](https://github.com/googlecreativelab/quickdraw-dataset).

## Cómo se hizo

[DECISIÓN DE DISEÑO] El punto que toca el canto se desplaza de un extremo de la base al otro mientras la taza se inclina. Con el punto de apoyo fijo, la taza atravesaba el tablero al empezar a caer. La salida nueva conserva la velocidad y el giro del último instante de apoyo. La taza se mantiene entera y rebota como una pieza rígida. Al quedar de lado, avanza lo que corresponde al giro de su radio exterior y se detiene a 2,653 s. [Criterio fijado antes de dibujar](criterio.md) · [Prueba del primer cálculo](contactos_intento1.json) · [Apoyos y caída corregidos](contactos.json).

La evaluación de movimiento y visibilidad corresponde a este ejercicio. El juez y la revisión externa figuran como **NO EJECUTADA** para T30.

## Regenerar

Desde la raíz del estudio, ejecuta estos comandos en orden.

```powershell
$p = 'proyectos/02_trazo_natural/nivel_5_movimiento/taza_cae'
python -B -I "$p/poses.py"
python -B -I "$p/contactos.py"
python -B -I "$p/animar.py" fija
python -B -I "$p/animar.py" orbita
python -B -I "$p/comprobar_entrega.py"
python -B -I "$p/naturalidad.py"
```
