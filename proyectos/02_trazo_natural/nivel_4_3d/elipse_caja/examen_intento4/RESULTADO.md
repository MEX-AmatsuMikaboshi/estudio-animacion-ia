# T15 · Examen, intento 4 (el último): FALLIDO

Claude, 2026-11-28, 18:19–18:55 (reloj de la PC). El criterio es el mismo de `../criterio.md` y no se bajó.

## Qué cambió

- **La mano v15** (`herramientas/trazo_mano_v15.py`): la misma red de siempre, pero **desde cero** (pesos al azar, semilla 15). No copia nada de Quick, Draw! ni de la v8. Aprendió **solo** con trazos de diseñador al ritmo de la tableta (`datos_mano_v14.npz`: personas de la referencia; las del control nunca se usaron). Fueron 4 corridas de 5 min en la GPU, por el vigilante (`mano_v15_c1..c4.pt`, `salida_entreno_v15_c2..c4.txt`, `gpu_entreno_v15_c*.csv`; la salida de la c1 no se guardó en archivo).
- Todo lo demás es igual que en el intento 3: semilla 1515, semillas de mano 5000, planeador v2 y repasos medidos (0,85). El examen usa la **c3** (`examen_intento4.py` llama al código de `examen_intento3.py` con otra mano y otra carpeta).

## Desarrollo (antes del examen) [MEDIDO con `diagnostico_v14.py`, semilla 15]

| mano | puntos por trazo (mediana) | giro entre pasos (mediana) | forma | naturalidad |
|---|---|---|---|---|
| v14 c3 (intento 3) | 19 | — | — | 86,4 |
| v15 c1 | 16 | 5,6° | 0,63 % | 79,2 |
| v15 c2 | 18 | 3,8° | 0,59 % | 82,4 |
| v15 c3 | 16 | 3,0° | 0,56 % | 87,5 |
| v15 c4 | 18 | 2,6° | 0,55 % | 87,6 |
| diseñadores del control | **42** | 2,4° | — | 85,9 |

- **Meta de desarrollo (≥ 30 puntos por trazo): FALLIDA en las 4 corridas.** Era un filtro nuestro, no una prueba del criterio. Como era el último intento, corrí el examen de todos modos para tener el número del juez. [DECISIÓN DE DISEÑO]
- **Hipótesis descartada:** "los pocos puntos son una costumbre heredada de Quick, Draw!". Aprendiendo desde cero, la mano sigue con 16–18 puntos.
- **Lo que sí se encontró** (`diagnostico_v15_tiempo.py` y `diagnostico_v15_tiempo_mano_v15_c2.json`): si se le dan los puntos verdaderos, el reloj de la red sortea igual que el diseñador (mediana de 5 ms en los dos). Además, el dibujante (`trazo_espacio3d.Dibujante`) **reescala** el tiempo de cada trazo a la velocidad del diseñador, así que los milisegundos no vienen de la mano. Lo que falla son los **pasos en el espacio**: dibujando sola, la mano da pasos de ~2,9 % del trazo, contra 0,36 % del diseñador. En los datos de entrenamiento, un trazo del mismo largo (0,35–0,5 unidades) tiene 34 puntos y la mano pone 16–18.
- Afinar el sorteo del reloj (`temp_dt` 0,6, `diagnostico_v15_tempdt.py`) casi no cambia nada: 18 → 20 puntos. Camino descartado.

## Examen (semilla 1515, mano v15 c3) — `examen.json`, `salida_juez.txt`

| prueba | resultado | meta | estado |
|---|---|---|---|
| 1 forma | media 0,58 %, peor 1,16 % | ≤ 2 % y ≤ 5 % | APROBADA |
| 2a aristas | 0,80° de media | ≤ 2° | APROBADA |
| 2b puntos de fuga | 100 % de 72 familias ≤ 5° | ≥ 90 % | APROBADA |
| 2c elipses | 100 % ± 5° (peor 0,47°) | ≥ 90 % | APROBADA |
| 3 naturalidad | 86,4 (elipses 84,3; cajas 86,7; diseñador 85,9) | ≥ 80 | APROBADA |
| 4 juez reentrenado (CPU, 4 épocas, `juez_cpu_intento4.json`) | **87,0 %** (acierta 79,1 % de los humanos y 95,0 % de la mano) | ≤ 60 % | **FALLIDA** |
| 5 hoja a ciegas | Claude **24/24** (`apuesta_claude.json`, escrita antes de abrir `clave.json`) | — | **FALLIDA**; revisión externa NO EJECUTADA |

Intentos anteriores del juez: 81,4 %, 85,3 % y 85,6 %. Este, 87,0 %, es el peor.

## Conclusión

Cuatro intentos FALLIDOS: T15 queda en `[!]` y el usuario decide. La mano dibuja la elipse y la caja con la forma y la perspectiva casi exactas, y con naturalidad de diseñador en las 12 medidas, pero el juez la reconoce trazo por trazo. La pista más fuerte sigue siendo el muestreo: pasos largos, pocos puntos. No es herencia de Quick, Draw! ni del reloj; parece que la mano se desvía al dibujar sola (sus propios pasos la llevan a situaciones que no vio al aprender).

**Ideas para después (no probadas):**
1. Entrenar con "muestreo programado" (*scheduled sampling*: a veces la red sigue desde sus propios pasos y no desde los verdaderos).
2. Medir primero, con los puntos verdaderos, el tamaño medio del paso que predice la red (la misma prueba que se hizo con el reloj).
3. Revisar las reglas del dibujo que cortan el trazo (`levanta`, `en_final > 15`, atascos, en `trazo_mano_v12.dibujar`).
4. La hoja a ciegas se gana por el contenido (pregunta abierta en `REVISAR_EN_LA_MANANA.md`).

## Comandos (para regenerar)

Los entrenamientos y el examen se corren desde la raíz; los diagnósticos y el juez, desde `proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/`.

- Entrenar: `python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/gpu_entreno_v15_cN.csv -- python -I herramientas/trazo_mano_v15.py entrenar --minutos 4.3` (después de cada una, copiar `mano_v15.pt` a `mano_v15_cN.pt`).
- Desarrollo: `python -I ../../nivel_2_figuras/cpu.py diagnostico_v14.py --mano mano_v15_c3.pt --clase v14`.
- Reloj: `python -I ../../nivel_2_figuras/cpu.py diagnostico_v15_tiempo.py --mano mano_v15_c2.pt`.
- Examen: `python -I ../../nivel_2_figuras/cpu.py examen_intento4.py` (desde la carpeta `elipse_caja`).
- Juez: `python -I ../../nivel_2_figuras/cpu.py juez_cpu.py --planeador v2 --mano v14 --pt mano_v15_c3.pt --prob-repaso 0.85 --epocas 4 --sufijo _intento4 --cache trazos_mano_juez_v4.npz`.

GPU: 4 corridas, temperatura máxima 69–71 °C. El vigilante registró picos de 147–184 W a pesar del tope de 120 W. Todas terminaron con un código raro de Windows (3221226505) al cerrar, **después** de guardar su punto de control.
