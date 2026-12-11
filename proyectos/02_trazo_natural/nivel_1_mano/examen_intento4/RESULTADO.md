# T06 · Examen del nivel 1 · Intento 4 (mano v4) — FALLIDO en el juez

Claude, 2026-11-28, 04:06–04:40. Era el último intento: T06 pasa a `[!]` y se sigue con T07 usando la **mano v4**.

## Qué cambió (en sencillo)

En las manos v1 a v3, el tiempo entre puntos venía de afuera (copiado de trazos humanos) y la red solo decidía cuánto moverse. En la pantalla de Quick, Draw!, el tiempo y el movimiento van juntos: el aparato anota un punto cuando la pluma se mueve.

La **mano v4** (`herramientas/trazo_mano_v4.py`) hace dos preguntas en cada paso:
1. ¿Cuánto tiempo pasa hasta el siguiente punto? Escoge una de 80 cajitas: 1, 2, …, 60 ms y luego cajitas que crecen hasta 3 000 ms.
2. Sabiendo ese tiempo, ¿cuánto se mueve y si ya levanta la pluma?

Lo demás:
- **Datos:** los mismos pares de la v1 (`nivel_1_mano/datos_mano.npz`).
- **Arranque:** con la entrada y la GRU de la v1; las dos cabezas son nuevas. [DECISIÓN DE DISEÑO]
- **Entrenamiento:** 15 minutos con el vigilante, hasta el paso 32 229 y la época 86. Máximo 80 °C y 200 W, con 12 s de pausa para enfriar. Modelo: `nivel_1_mano/mano_v4.pt`. Registro: `salida_entrenar_v4.txt` y `gpu_entreno_v4.csv`.

## 1. Validación (no es el examen): v4 contra v2 — APROBADA (mejora)

Son 480 guías de validación del intento 2. Datos en `comparar_v4.json` [MEDIDO con `comparar_v4.py`].

| Medida | Persona | Mano v2 | **Mano v4** |
|---|---|---|---|
| Llamados humanos por el juez del intento 2 (entrenado contra la v2) | 396 | 30 | **257** |
| Naturalidad (`trazo_naturalidad.py`) | 95,5 | 92,7 | **94,4** |
| Error de forma | 0,28 % | 0,99 % | **0,69 %** |
| Correlación paso–intervalo (mediana) | −0,081 | +0,087 | **−0,079** |
| Giro mediano entre pasos (rad) | 0,095 | 0,142 | 0,134 |
| Pasitos cortos (mediana) | 5,8 % | 12,3 % | 9,8 % |
| Último punto sin moverse | 46,5 % | 15,0 % | 12,7 % |

El juez del intento 2 nunca vio a la v4, así que esa fila es solo una pista. Las medidas que no dependen de ningún juez también mejoran, salvo el último punto quieto.

**Hoja a ciegas de validación** (`hoja_validacion_a_ciegas.png`; clave en `hoja_validacion_clave.json`): Claude acertó 16 de 24 (`lectura_ciega_validacion.txt`).

## 2. Examen — FALLIDO (2 de 3 metas)


| Meta | Resultado | Estado |
|---|---|---|
| Juez reentrenado ≤ 60 % | **74,7 %** (IC 95 %: 72,4–76,8 %) | **FALLIDA** |
| Naturalidad ≥ 80 | **94,0** (personas 95,8) | APROBADA |
| Forma ≤ 5 % | **0,75 %** (22 de 720 trazos pasan de 5 %; el peor, un zigzag, llega a 17 %) | APROBADA |

- **Avance:** el juez bajó de 93,4 % (intento 1) a 87,5 % (intento 2) y ahora a 74,7 %.
- **Ojo:** la validación del juez todavía subía en la época 16 (0,716 → 0,749), así que con más épocas tal vez acertaría un poco más. No se cambió la receta.
- **Hoja a ciegas del examen** (`hoja_a_ciegas.png`; con rótulos en `hoja_rotulada.png`; clave en `clave.json`): Claude acertó **12 de 24, justo el azar**, escribiendo sus respuestas antes de abrir la clave (`lectura_ciega.txt`). A simple vista ya no se distingue; el juez sí.
- **Revisión externa:** NO SE PIDIÓ, porque el examen automático no pasó (PROMPT, sección 4).

## 3. Qué la delata todavía [MEDIDO]

- **El último punto.** Las personas se quedan quietas en el mismo píxel antes de levantar el dedo en el 44 % de los trazos del examen. La mano v4, solo en el 12 %. La causa probable: el ruido de ±0,5 píxel que se puso a los datos de entrenamiento de la v1 convierte el "quedarse quieto" en un temblor pequeño. [hipótesis, sin probar]
- **El giro.** Cambia de dirección entre pasos más que una persona (0,134 contra 0,095 rad) y da más pasitos cortos. Es probable que también venga de ese ruido; la v3 lo quitó suavizando, y los pasos quedaron demasiado parejos.
- **Duración.** Los trazos son algo más cortos en puntos y en tiempo (mediana: 921 ms y 50 puntos, contra 1 155 ms y 60,5 en las personas).

## 4. Ideas para T11 (no se hicieron aquí)

1. Que la mano aprenda a "quedarse quieta" con una salida propia (paso cero sí o no), entrenada con el trazo humano sin ruido.
2. Ruido de medio píxel solo para la densidad, quitándolo al medir la entrada (entradas limpias, metas con ruido), o ruido más chico (±0,25).
3. Ajuste fino adversario de la mano contra el juez.

## Comandos (desde la raíz del estudio)

```
python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_1_mano/gpu_entreno_v4.csv -- python -I herramientas/trazo_mano_v4.py entrenar --minutos 15
python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento4/comparar_v4.py
python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento4/hoja_validacion.py
python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_1_mano/examen_intento4/gpu_preparar.csv -- python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento4/preparar.py
python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_1_mano/examen_intento4/gpu_juez.csv -- python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento4/examen.py entrenar
python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento4/examen.py evaluar
```

Notas técnicas:
- El entrenamiento de la mano y el del juez vuelven a cerrarse con 0xC0000409 **después** de guardar (igual que antes); los modelos cargan bien.
- Al empezar se detuvo un proceso colgado de la prueba de GPU de T02 (`nivel_0_datos/prueba_gpu.py`, iniciado a las 02:17), que seguía apareciendo en la tarjeta.

Datos: Google Creative Lab, The Quick, Draw! Dataset (raw), CC BY 4.0, https://github.com/googlecreativelab/quickdraw-dataset
