# T60 · Construcción y movimiento de un perro

[DECISIÓN DE DISEÑO] El primer ejercicio será un perro adulto de cuerpo medio y pelo corto. Su perfil y su vista de tres cuartos saldrán del mismo esqueleto. La hoja es un esquema de estudio con volúmenes simples y una línea que une la cola, el lomo y el cuello. El hocico está indicado con una caja. [Hoja de construcción](construccion_perro.png) · [Fuentes de anatomía y movimiento](fuentes.md).

## Construirlo en tres dimensiones

1. Poner la caja del pecho y la de la pelvis a ambos lados de una columna articulada. Añadir cuello, cráneo y hocico. Dar al pecho una sección ovalada y usar la inclinación de la pelvis para situar las patas de atrás.
2. Armar cada pata delantera desde la escápula con hombro, codo, carpo y apoyo. Armar cada trasera desde la pelvis con cadera, rodilla, corvejón y dedos. Dibujar la rodilla alta y hacia delante en la pose de ejemplo. El corvejón, más bajo, marca la esquina posterior y los dedos cargan el apoyo.
3. Girar el conjunto para mirar de perfil, de frente, por detrás y en tres cuartos. El motor de profundidad decide cuándo una masa tapa una pata. La mano del estudio da peso de línea a cada borde visible.
4. Mantener el mismo orden de piezas para comparar proporciones. Una variante baja y alargada cambia la longitud del tronco y el despeje al suelo. Una más alta y ligera cambia el cuello, la caja del pecho y la longitud de las patas. La primera caricatura exagerará una sola masa por versión para que se pueda juzgar su efecto.

## Cómo se probaría

- **Giro.** Revisar identidad y posición de cada articulación, contactos en suelo y qué pata queda tapada. Comparar perfil y tres cuartos con las mismas coordenadas 3D.
- **Caminata.** Marcar cuatro contactos separados y comprobar que, en el patrón de referencia, cada trasera precede a la delantera del mismo lado. Registrar cuadros de apoyo y de avance de cada pata, separación de los pasos y deslizamiento sobre el piso.
- **Trote.** Alternar las dos parejas diagonales. Medir el desfase dentro de cada pareja y la separación entre parejas. Las láminas de Muybridge y la figura 3 del estudio de Catavitello y colegas servirán para cotejar las poses y el orden de apoyo.
- **Lectura visual.** Mostrar una silueta simple y la construcción lado a lado. Mirar si se distingue el pecho de la pelvis, si la pose carga el peso sobre las patas en apoyo y si las proporciones se conservan al girar.

[DECISIÓN DE DISEÑO] La construcción propone una escala donde la altura a la cruz es una unidad. Las posiciones de la hoja son de ensayo. Las comparaciones de marcha, colisión y proporciones de la futura animación quedan **NO EJECUTADAS**.

La hoja se regenera desde la raíz del estudio, en CPU.

```powershell
python -I -B -X utf8 investigacion/14_trazo_natural/perro/hoja.py
```
