# Examen del nivel 2 (figuras), intento 1 — FALLIDO en el juez

Claude, 2026-11-28 11:38–11:55. **Nada está aprobado: todo es propuesta para el usuario.**

## Qué se examinó

- **La máquina**: el planeador (sortea el plan de una persona real: cuántos trazos, dónde empieza, hacia dónde va, cuánta vuelta da, las pausas) + la **mano v5** (`nivel_2_figuras/mano_v5.pt`, paso 55 487), con **lambda = 1** (la forma se acerca a la de la persona del plan).
  - La mano v5 es la v4 que siguió aprendiendo con trazos de cuadrados, triángulos, hexágonos, estrellas y octágonos (~15 min en total, en tres corridas; la última de 5 min en modo suave, 70 °C y pico de 183 W un instante, ~80 W de promedio).
  - Antes del examen se comparó con la v4 en 200 figuras (mismos planes): naturalidad **88,0 contra 84,0** (personas 93,4), error de forma 0,72 % contra 0,79 %, trazos descarrilados (> 25 %) **0 contra 1**. Por eso se usó la v5. [MEDIDO: `comparar_v5.py`, `comparar_v5.json`]
- **Las personas**: dibujos de la "reserva" de Quick, Draw! (nunca usados para planes ni para entrenar la mano), con el mismo filtro que los planes.
- 5 figuras (círculo, cuadrado, triángulo, hexágono, estrella) × 460 dibujos de cada lado: 300 para entrenar al juez, 60 para validar y **100 para el examen**.

## Los tres números

| Prueba | Meta | Resultado | Estado |
|---|---|---|---|
| Juez reentrenado desde cero contra la mano v5 (por trazo, exactitud balanceada) | ≤ 60 % | **69,6 %** (IC 95 % 67,2–71,9) | **FALLIDA** |
| Naturalidad (`trazo_naturalidad.py`, dibujos completos) | ≥ 80 | **90,8** (personas 94,5) | APROBADA |
| Forma (error medio trazo–guía) | ≤ 5 % | **0,98 %** (mediana 0,35 %; 7 trazos de 683 pasan de 10 %) | APROBADA |

- El juez acierta 77 % de las personas y 62 % de la mano. Por figura: círculo 61 %, cuadrado 68 %, triángulo 70 %, hexágono 71 %, estrella 75 %.
- Comparado con el nivel 1 (74,7 % con la mano v4), el juez se confunde más, pero todavía no llega a 60 %. Ojo: aquí el juez entrenó con menos trazos (3 958) y en validación seguía subiendo (72 % en la época 16), igual que en T06. Misma receta de 16 épocas para que se pueda comparar.

## Lectura a ciegas de Claude

`hoja_a_ciegas.png` (24 figuras, 12 y 12): **12 de 24 = azar** (`lectura_ciega.txt`). Lo curioso: las dos "personas" más locas que vi (la 3, un triángulo hecho garabato, y la 16, una estrella aplastada) eran la **mano descarrilada**. O sea, cuando la mano falla, falla "como un niño descuidado", no como una computadora.

## El dibujo completo: ¿planea como la gente? [MEDIDO, `examen.py` → `medicion.json`, `dibujo_completo`]

Casi igual en número de trazos, dirección (contra o a favor del reloj), dónde empieza y cuánta vuelta da (distancias KS de 0,02 a 0,2). Diferencias que se notan:
- **Hexágono: la mano termina más rápido** (3,9 s la persona, 2,7 s la mano; KS 0,46).
- Cuadrado y triángulo: la mano **hace pausas más largas** entre trazos (521 contra 404 ms en el cuadrado).
- La mano "no pasa el filtro" en 30 de 500 dibujos (sobre todo estrellas: 15), contra 0 de las personas: son los descarrilados.

## Qué delata a la mano (por trazo) [MEDIDO, `diagnostico.py` → `diagnostico.json`]

| Medida (mediana) | Personas | Mano v5 |
|---|---|---|
| Giro entre un paso y el siguiente | 0,083 rad | **0,121 rad** (tiembla de dirección) |
| Se queda quieta en el último punto | 32 % | **16 %** |
| Duración del trazo | 1 562 ms | **1 261 ms** |
| Puntos por trazo | 69 | 57 |

Son las **mismas huellas del nivel 1** (T06): la mano las trae desde ahí.

## Intento 2 (en `../examen_intento2/`)

Barrido rápido en validación (`barrido_temperatura.py`, solo grupo "validacion"): bajar la **temperatura** de la mano (menos azar en cada paso) quita giro y alarga los trazos sin perder naturalidad:

| Temperatura | Giro | Quieta al final | Duración | Naturalidad | Forma |
|---|---|---|---|---|---|
| personas | 0,084 | 31 % | 1 543 ms | 93,8 | — |
| 1,0 | 0,124 | 17 % | 1 074 ms | 90,3 | 0,53 % |
| 0,8 | 0,109 | 18 % | 1 207 ms | 90,8 | 0,50 % |
| 0,6 | 0,100 | 19 % | 1 366 ms | 89,2 | 0,42 % |

El intento 2 usa temperatura **0,7** y personas nuevas. No arregla el "quedarse quieta al final" (eso pide reentrenar la mano: T11).

## Comandos (desde la raíz del estudio)

| Qué | Comando |
|---|---|
| Comparar v4 y v5 (CPU, 30 s) | `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_2_figuras/comparar_v5.py` |
| Preparar dibujos (CPU, 30 s) | `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_2_figuras/examen/preparar.py --mano v5` |
| Entrenar el juez (GPU, 2 min) | `python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_2_figuras/examen/gpu_juez.csv -- python -I proyectos/02_trazo_natural/nivel_2_figuras/examen/examen.py entrenar --continuar` |
| Evaluar y hojas (CPU, 1 min) | `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_2_figuras/examen/examen.py evaluar` |
| Diagnóstico por trazo | `python -I proyectos/02_trazo_natural/nivel_2_figuras/examen/diagnostico.py` |

`cpu.py` corre cualquier script de la carpeta **solo en el procesador** (le esconde la gráfica a PyTorch): con la mano ya entrenada, dibujar y evaluar no necesitan la GPU.

Nota: el juez se cerró con el código 0xC0000409 **después** de guardar todo (igual que en T06); no afecta los resultados.

Datos: Google Creative Lab, *The Quick, Draw! Dataset* (raw), CC BY 4.0, https://github.com/googlecreativelab/quickdraw-dataset.
