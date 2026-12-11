# T40 · La taza se desliza hasta el plato

La taza arranca tras un empuje fuera de cuadro, se inclina levemente al pasar de la madera al plato y termina quieta en el centro. Reutilicé la taza y la mesa del catálogo y el fondo de la cocina. [Video](taza_plato.mp4) · [Tira de cuadros](tira.png) · [Detalle a 1080p](detalle.png).

[DECISIÓN DE DISEÑO] La escena usa una variante de plato de 250 mm de diámetro, con centro plano a 7 mm sobre la mesa y un bisel exterior que llega a ras del tablero. La trayectoria usa coeficientes efectivos de fricción de 0,055 en la madera y 0,075 desde el contacto con el plato. Los valores controlan el ritmo de la animación. La inclinación se calcula con la forma de las superficies, sin integrar las fuerzas ni los pares de giro. [Fricción cinética, OpenStax](https://openstax.org/books/university-physics-volume-1/pages/6-2-friction) · [Tiempo y espaciado del nivel 5](../../../../investigacion/14_trazo_natural/movimiento/como_se_anima.md).

## Contacto y frenado

- [MEDIDO] El recorrido es de **480,28 mm**. La taza alcanza **0,70 m/s** al acabar el empuje a los **0,75 s**, toca el bisel a los **1,123 s** y se detiene a los **1,801 s**. El frenado horizontal pasa de **0,539 a 0,735 m/s²**.
- [MEDIDO] En **1 235 instantes** se probaron **9 981 puntos de la malla por instante**, incluidos vértices y puntos en las caras. El apoyo pasa de la mesa a ambas superficies y luego al plato. El mayor error de contacto y el mayor cruce numérico fueron menores de **10⁻¹⁴ mm**, con una tolerancia de **0,01 mm**.
- [CÁLCULO] La cara inferior de la taza se coloca en el primer apoyo del perfil, comprobando los extremos y los cambios de pendiente. El perfil en el centro del recorrido acota todo el ancho del plato. Las paredes de la taza ganan altura más rápido de lo que sube el bisel al inclinarlas, y el asa conserva al menos **3,43 mm** de holgura. Al detenerse, la base completa queda dentro de la zona plana, con **23,94 mm** de margen al bisel. [Criterio](criterio.md) · [Medidas por dibujo](medidas.json).

## Imagen y línea

- [MEDIDO] Al decodificar el MP4 salieron **70 cuadros a 1920 × 1080 y 24 fps**, con **35 pares idénticos**. Se obtuvo **0 desacuerdos en 13 901 475 comparaciones** de visibilidad de guías y tinta. En los cuadros de apoyo, la sombra oscureció al menos **41,58 niveles RGB** sobre la madera y **38,90** sobre el plato. [Medidas por dibujo](medidas.json).
- En la tira se distingue primero la sombra sobre la madera, luego el contacto con el canto del plato y al final el apoyo centrado. La inclinación es discreta desde esta cámara. En el detalle se distinguen el contorno del asa, el borde interior de la taza y los filetes del plato. [Tira decodificada](tira.png) · [Detalle](detalle.png).
- [MEDIDO] Comparé **9 elipses entintadas** de tres cuadros con **3 contornos elípticos a mano** de dos diseñadores de OpenSketch. El hueco mediano del cierre fue **0 %** en nuestra tinta y **3,61 %** en los bocetos. El desvío radial mediano frente a una elipse ajustada fue **0,18 %** y **1,03 %**, respectivamente. La muestra es pequeña y corresponde a otros objetos. El resultado describe la forma de la línea. El examen de naturalidad del movimiento queda **NO EJECUTADO**. [Datos de la comparación](comparacion.json) · [OpenSketch](https://repo-sam.inria.fr/d3/OpenSketch/).

## Regeneración

Desde la raíz del estudio, en CPU y con FFmpeg ya instalado:

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_10_escenas/taza_plato/generar.py
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_10_escenas/taza_plato/generar.py --comparar
```
