# Nivel 2 · Figuras de varios trazos (T07) — notas de trabajo

Claude, 2026-11-28, vuelta 1 (04:31–05:05). **Todo es propuesta; nada está aprobado.** Examen: NO EJECUTADO todavía.

## Qué hay aquí (abrir en este orden)

1. `hoja_mano.png`: 10 figuras de cada tipo hechas por el **planeador + la mano v4**. La guía va en gris, el trazo encima coloreado por velocidad (azul = lento, rojo = rápido), el punto verde es donde empieza cada trazo y el número, su orden.
2. `hoja_humanos.png`: 10 figuras humanas de cada tipo, de la **reserva** (dibujos de los que no salió ningún plan).
3. `hoja_a_ciegas.png`: 15 de la máquina y 15 humanas mezcladas, sin rótulo. Clave en `clave_hoja.json`; mi lectura a ciegas en `lectura_ciega_hoja.txt`.
4. `plan_humano.json`: cómo planea la gente cada figura [MEDIDO]. `planes_entreno.json`: los ~50 000 planes sueltos que usa el planeador.

## Cómo funciona (en sencillo)

- **El planeador** (`herramientas/trazo_figuras.py`, clase `Planeador`) no inventa el plan: **sortea el plan de una persona real** (de la parte "entreno", 60 % de cada categoría): en cuántos trazos hizo la figura, dónde empezó cada trazo, hacia dónde fue, cuánta vuelta dio (si se pasó o no llegó) y cuánto tardó entre trazo y trazo. También copia su proporción ancho/alto y el giro de sus esquinas.
- Ese plan se aplica a la **figura ideal** (círculo perfecto, polígono regular, estrella regular de contorno o pentagrama). Cada trazo del plan se vuelve una guía y **la mano v4** lo dibuja. [DECISIÓN DE DISEÑO]
- "Dónde va un trazo" se mide con el ángulo alrededor del centro del dibujo (una vuelta = 360°; el pentagrama de un tirón da dos vueltas).

## Lo que hace la gente [MEDIDO con `python -I herramientas/trazo_figuras.py medir`, salida en `salida_medir.txt`]

| Figura | Planes útiles | De un solo trazo | Contra el reloj (1.er trazo) | Dónde empieza (los 2 más comunes) | Se pasa de la vuelta | Pausa entre trazos (mediana) |
|---|---|---|---|---|---|---|
| círculo | 10 072 / 10 530 | 97 % | **84 %** | arriba 46 %, arriba-derecha 30 % | 83 % | 663 ms |
| cuadrado | 8 541 / 8 968 | 84 % | **79 %** | arriba-izquierda **83 %** | 54 % | 451 ms |
| triángulo | 9 879 / 11 080 | 82 % | 60 % | arriba 46 %, abajo-izquierda 40 % | 50 % | 540 ms |
| hexágono | 8 077 / 9 278 | 74 % | **36 %** (casi 2 de 3 van a favor del reloj) | arriba-izquierda 54 %, arriba 20 % | 32 % | 420 ms |
| estrella | 6 267 / 7 369 | 83 % | **26 %** | abajo-izquierda 35 %, arriba-izquierda 24 % | 57 % | 420 ms |
| octágono | 6 924 / 7 798 | 66 % | 33 % | arriba-izquierda 52 %, arriba 22 % | 47 % | 461 ms |

- Estrella: **59 % pentagrama de un tirón** (cruzando líneas) y 41 % de contorno.
- Hallazgo: el círculo y el cuadrado van **contra el reloj**, pero el hexágono, el octágono y la estrella van **a favor del reloj**. No tengo fuente que lo explique [SIN VERIFICAR la causa]; el planeador lo copia sin explicarlo.
- Se rechazan los dibujos con algún trazo que pasa por el centro (rayas internas, rellenos) o que no dan cerca de una vuelta (o dos en el pentagrama): 4 % a 15 % según la figura (detalle en `plan_humano.json`, campo `rechazados`).
- Cuidado con dos campos: el `hueco_cierre_frac` solo tiene sentido en figuras de un trazo (en las de varios mide del final del último al inicio del primero), y la `fase_esquinas_grados` del cuadrado da medianas raras porque es un ángulo que da la vuelta (45° y −45° son lo mismo); el planeador usa la fase de cada persona, no la mediana.
- El "se pasa" del círculo (83 %) no es el 59 % de T02 porque aquí se mide la vuelta alrededor del centro del dibujo y en T02 con otro método; los dos son [MEDIDO] pero no comparables.

## Primera hoja: qué salió (vuelta 1)

- **Lectura a ciegas de Claude: 24 de 30 aciertos** (`lectura_ciega_hoja.txt`). O sea, **todavía se nota**. Lo que me delató a la máquina fue sobre todo **la forma**: estrellas, pentagramas y hexágonos exactos y simétricos. El movimiento (velocidad, esquinas lentas) se ve parecido al humano.
- **La mano v4 se descarrila en 4 de 50 figuras** (vistas en `hoja_mano.png`: círculo 5, triángulos 3 y 9, estrella 7): en esquinas agudas o figuras chicas se sale de la guía y se va lejos. La v4 solo aprendió con línea, garabato, zigzag y círculo; nunca vio polígonos.
- Los hexágonos abiertos (sin cerrar) son correctos: la gente también los deja así (planes con 0,75 a 0,9 vueltas).

## Siguientes pasos (en orden)

1. **Forma con imperfección humana**: un perilla `lambda` de 0 a 1. Con 0 la figura es la ideal; con 1 los vértices son los de la persona del plan (el punto más lejano en la dirección de cada vértice ideal; en el círculo, el radio humano suavizado). Así se puede decidir cuánto se cambia la forma (para el anime, el puente, querremos poco). [DECISIÓN DE DISEÑO, pregunta para el usuario]
2. **Mano v5 con figuras**: continuar el entrenamiento de la v4 sumando trazos de square, triangle, hexagon, star y octagon (solo de la parte "entreno" de `trazo_figuras.particion`) para que no se descarrile en esquinas.
3. Examen del nivel 2 como en T06: juez reentrenado ≤ 60 % (por trazo) + medidas de dibujo completo (número de trazos, inicio, dirección, cierre, pausas) contra la reserva humana + naturalidad ≥ 80 + hoja a ciegas.

## Comandos

| Qué | Comando (desde la raíz del estudio) |
|---|---|
| Medir los planes humanos (CPU, 20 s) | `python -I herramientas/trazo_figuras.py medir` |
| Hojas de esta vuelta (GPU, 10 s) | `python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_2_figuras/gpu_hoja.csv -- python -I proyectos/02_trazo_natural/nivel_2_figuras/hoja_figuras.py` |

Datos: Google Creative Lab, *The Quick, Draw! Dataset* (raw), CC BY 4.0, https://github.com/googlecreativelab/quickdraw-dataset.
