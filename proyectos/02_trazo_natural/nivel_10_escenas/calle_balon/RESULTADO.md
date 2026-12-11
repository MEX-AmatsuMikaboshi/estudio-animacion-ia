# T44 · La calle y el balón

Un balón rueda por la banqueta, baja la guarnición y se detiene cerca de la tapa de alcantarilla. El plano general muestra la fachada, la puerta y el bote de basura. El plano bajo sigue la acción con la guarnición en diagonal. [Video](calle_balon.mp4) · [Imagen de la calle](calle.png) · [Tira de cuadros decodificados](tira.png).

## Sección y apoyos

[DECISIÓN DE DISEÑO] La banqueta mide 2,55 m en total y deja 1,80 m libres para el paso. El peralte elegido es 150 mm y el radio del canto, 22 mm. La norma aporta los rangos de ancho y altura. El radio del canto, la cámara y el ritmo son decisiones de la escena. [NOM-004-SEDATU-2023, apartado 8.1.1 y tabla 38](https://www.diariooficial.gob.mx/normasOficiales/9421/sedatu/sedatu.html) · [Criterio](criterio.md) · [Plano y parámetros](plano.json).

[MEDIDO] Cinco controles de apoyo dieron **0 mm** de desfase. El marco de la tapa queda al ras del arroyo y sus barras sobresalen 4 mm. El bote conserva 22,65 mm de margen dentro de la franja de mobiliario. El balón pasa con al menos 486,82 mm de holgura conservadora respecto a la tapa en el espacio 3D, aunque ambos se superponen en pantalla. [Bote del catálogo](../../catalogo_objetos/bote_basura/ficha.md).

## Recorrido y giro

[MEDIDO] El balón avanza **2,52 m** y gira **3,65 vueltas**. Empieza a bajar por el canto a los **1,240 s**, se separa a los **1,277 s** y da el primer golpe contra el arroyo a los **1,417 s**. Los dos rebotes se elevan **43,62 mm** y **12,72 mm** sobre el punto de apoyo. Se asienta a los **1,708 s** y se detiene a los **2,870 s**.

[MEDIDO] Se evaluaron **2 049 instantes** contra los segmentos del perfil que se triangula. La diferencia máxima de apoyo fue **0,0263 mm** en el canto y la penetración quedó por debajo de la tolerancia de **0,01 mm**. La diferencia máxima entre distancia recorrida y arco girado en los tramos apoyados fue menor de **10⁻¹² mm** entre muestras. [Programa del movimiento](movimiento.py).

## Imagen y video

- **Formato y visibilidad · APROBADA.** [MEDIDO] El MP4 contiene **104 cuadros de 1920 × 1080 a 24 fps**, con **52 pares idénticos** y croma neutro en todos los cuadros decodificados. Los **17 dibujos** de reposo final son idénticos. Los controles de rayos y profundidad proyectada dieron **0 desacuerdos en 42 737 854 comparaciones**. [Medidas por dibujo](medidas.json).
- **Contacto y movimiento · APROBADA.** La curva se lee donde las juntas de la guarnición pasan del frente a la parte alta. Las costuras cambian mientras rueda el balón y quedan quietas al final. Las rayas rasantes marcan el piso bajo el balón. El segundo rebote es sutil en miniatura. La tapa deja ver su relieve incluso en el plano general. [Tira de cuadros](tira.png).
- **Geometría de la línea · diagnóstico medido.** El error radial mediano frente a una elipse ajustada fue **0,06 %** en los tres contornos del balón, **0,70 %** en los tres de la tapa y **1,03 %** en tres contornos humanos de OpenSketch. La distancia entre los extremos tuvo una mediana de **0 %** en nuestra tinta y **3,61 % de la diagonal** en el control humano. La muestra humana corresponde a otros objetos y es pequeña. Los resultados cuantifican lo regular que quedó la tinta. [Comparación](comparacion.json) · [OpenSketch](https://repo-sam.inria.fr/d3/OpenSketch/).
- **Naturalidad del movimiento · NO EJECUTADA.** La valoración visual del usuario queda pendiente.

## Regeneración

Desde la raíz del estudio, en CPU:

~~~powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_10_escenas/calle_balon/renderizar.py
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_10_escenas/calle_balon/generar.py --comparar
~~~

El guardián de memoria interrumpió el primer render completo. El primer comando guarda cada dibujo y lo reutiliza si un lote se interrumpe. Codifica el MP4 después de liberar la mano. El segundo calcula el diagnóstico espacial de la tinta frente a las elipses humanas de OpenSketch.
