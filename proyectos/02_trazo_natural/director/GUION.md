# Cómo escribir un guion para el director

El director arma un dibujo con piezas sencillas y se lo pasa a la mano, que lo traza como una persona.
Tú solo dices **qué piezas hay, de qué tamaño, cuál va junto a cuál y desde dónde se mira**.
El guion es un JSON. No hace falta calcular posiciones: el director las saca de las relaciones.

## Partes del guion

```json
{
  "modo": "3d",
  "piezas": [ { ... }, { ... } ],
  "camara": { "vuelta": 30, "altura": 20 }
}
```

- **modo**: `"2d"` (figuras planas en el papel) o `"3d"` (sólidos con perspectiva).
- **piezas**: la lista de figuras, en el orden en que se van a dibujar. La primera queda en el centro, sobre el piso.

### Cada pieza

- **figura**:
  - en 3d: `caja`, `pelota`, `cilindro`, `cono`, `piramide`;
  - en 2d: `rectangulo`, `cuadrado`, `triangulo`, `circulo`.
- **nombre**: una palabra para referirse a ella después, por ejemplo `"base"` o `"techo"`.
- **tamaño**: es opcional; 1 es una caja normal. Se puede dar de tres formas:
  - `"tam": [ancho, alto, fondo]` (en 2d, solo `[ancho, alto]`);
  - por separado con `"ancho"`, `"alto"` y `"fondo"`;
  - `"diametro"` para pelota, círculo, cilindro y cono, y `"lado"` para el cuadrado.
- **una relación** con una pieza ANTERIOR (solo una por pieza):
  - `"sobre": "base"`: apoyada encima, al centro;
  - `"en_la_punta_de": "techo"`: tocando la punta de una pirámide, cono o triángulo;
  - `"debajo_de": "x"`;
  - `"a_la_derecha_de": "x"` y `"a_la_izquierda_de": "x"`, con `"separacion": 0.2` opcional;
  - `"delante_de": "x"` y `"detras_de": "x"` (solo en 3d).

  Derecha, izquierda, delante y detrás son como se ven en el DIBUJO desde la cámara del guion. La pieza queda en el piso, junto a toda la pila de "x" (no flota). Si "x" es la caja de arriba de una torre, la pieza queda junto a la torre, en el suelo.

  Las demás relaciones:
  - `"dentro_de": "x"`, con el mismo centro.
- **corrimiento** (opcional): `[dx, dz]` en 3d o `[dx, dy]` en 2d. Mueve la pieza un poco desde donde la puso la relación.
- **giro** (opcional, solo en 3d): cuántos grados se voltea la pieza sobre sí misma, como girar una caja sobre la mesa.

Si una pieza va `sobre` otra y no le das ancho ni fondo, toma los de su apoyo. Por eso un techo queda del mismo ancho que la casa. Una pelota `en_la_punta_de` algo, sin diámetro, sale chica.

### La cámara (solo en 3d)

- **vuelta**: desde dónde se mira alrededor. 0 es de frente, 35 de tres cuartos, 90 de lado y 180 de atrás.
- **altura**: qué tan arriba está la cámara. 0 es a la altura del dibujo, 20–35 un poco desde arriba, 60 muy arriba, 89 desde encima, y un número negativo, desde abajo.
- **distancia** (opcional, 3.6 por omisión): con menos, la perspectiva es más fuerte; con más, más suave.

## Ejemplos

Un rectángulo, un triángulo encima y un círculo en la punta (2d):

```json
{"modo": "2d",
 "piezas": [
   {"nombre": "base", "figura": "rectangulo", "ancho": 1.4, "alto": 1.0},
   {"nombre": "techo", "figura": "triangulo", "alto": 0.9, "sobre": "base"},
   {"nombre": "bola", "figura": "circulo", "diametro": 0.42, "en_la_punta_de": "techo"}]}
```

Lo mismo en 3d, mirado de tres cuartos y un poco desde arriba:

```json
{"modo": "3d",
 "piezas": [
   {"nombre": "base", "figura": "caja", "tam": [1.4, 1.0, 1.0]},
   {"nombre": "techo", "figura": "piramide", "alto": 0.9, "sobre": "base"},
   {"nombre": "bola", "figura": "pelota", "diametro": 0.42, "en_la_punta_de": "techo"}],
 "camara": {"vuelta": 35, "altura": 20}}
```

Un cilindro con un cono encima, a la derecha de una caja, mirado de frente y desde abajo:

```json
{"modo": "3d",
 "piezas": [
   {"nombre": "caja", "figura": "caja"},
   {"nombre": "torre", "figura": "cilindro", "diametro": 0.6, "alto": 1.4, "a_la_derecha_de": "caja", "separacion": 0.3},
   {"nombre": "punta", "figura": "cono", "alto": 0.6, "sobre": "torre"}],
 "camara": {"vuelta": 0, "altura": -15}}
```

## Reglas

1. Cada relación apunta a una pieza que ya se nombró ANTES en la lista.
2. Una sola relación por pieza.
3. Solo se usan las figuras de la lista. Lo que no exista se arma con varias piezas; por ejemplo, un árbol es un cilindro y una pelota `sobre` él.
4. Si el director encuentra un error, dice qué corregir. Se corrige y se vuelve a mandar.
