# El juez v1 (T04): ¿este trazo lo hizo una persona o la máquina?

**Estado: APROBADA la meta de T04 (≥ 90 % en la prueba): sacó 99.2 %.** Es una propuesta para el usuario, no algo aprobado.

## Qué es, en sencillo

Una red chica (334 mil parámetros) que lee un trazo punto por punto: cuánto se movió en x, en y, cuánto tiempo pasó y qué tan rápido iba. Al final dice la probabilidad de que sea **humano**. La usaremos como **examen de naturalidad**: cuando la "mano" (T05) dibuje tan bien que el juez, reentrenado contra ella, ya no la distinga (≤ 60 %), el nivel pasa.

- Positivos: 54 038 trazos humanos de Quick, Draw! (formato raw, con tiempo). Fuente: Google Creative Lab, *The Quick, Draw! Dataset*, https://github.com/googlecreativelab/quickdraw-dataset, CC BY 4.0.
- Negativos ("de máquina"), cada uno a partir de un trazo humano o de nuestros trazos de antes:
  - `suavizado`: el mismo trazo humano, con su mismo tiempo, pero alisado (quita el temblor y el "píxel").
  - `vel_pareja`: el mismo camino humano recorrido a velocidad constante (lo que hace hoy el SVG animado).
  - `minimum_jerk`: el camino simplificado y alisado (la futura "guía") con la campana de velocidad por regla de Flash y Hogan 1985 (doi:10.1523/JNEUROSCI.05-07-01688.1985).
  - `mj_seno`: lo anterior + el temblor de seno que usa `motor_trazos.humanizar`.
  - `bezier`: curvas Bézier y arcos perfectos, a velocidad humana mediana (pareja o minimum jerk).
  - `motor`: trazos de 40 cabezas de `motor_trazos.py` (20 para entrenar, 20 solo para la prueba).
  - `calco`: los trazos del calco U01 v4.1 (la mitad para entrenar y la otra mitad para la prueba).
- **Disfraz** [DECISIÓN DE DISEÑO]: a la mitad de los negativos les copiamos el "muestreo" humano (los tiempos entre puntos de un trazo humano real, ~16 ms irregulares) y los redondeamos a píxeles como guarda Quick, Draw!. Así el juez no puede ganar fijándose solo en que los puntos vienen cada 16.67 ms exactos o en que no hay escalones de píxel: tiene que mirar el **movimiento**.
- Separación: los dibujos de prueba nunca se vieron al entrenar (90 % / 10 % por dibujo), y **3 categorías completas (eye, star, cup) nunca se vieron**. Quick, Draw! no dice quién dibujó cada cosa, así que **separar por persona no se puede**.
- Arquitectura [DECISIÓN DE DISEÑO]: 2 capas de convolución + GRU de ida y vuelta (2 capas, 96) + promedio y máximo. La idea de un juez recurrente con la trayectoria cruda viene de Leiva et al. 2025 (arXiv:2601.11700; ver `investigacion/14_trazo_natural/fuentes.md`).

## Resultados [MEDIDO] (`python -I herramientas/trazo_juez.py evaluar` → `evaluacion.json`)

| Tipo | Prueba (dibujos nuevos) | Con disfraz | Sin disfraz | Categorías nunca vistas (eye, star, cup) |
|---|---|---|---|---|
| **humano** (lo dice humano) | 99.15 % (7 514) | — | — | 99.27 % (1 503) |
| suavizado | 97.66 % | 96.06 % | 99.34 % | 96.81 % (con disfraz 93.6 %) |
| vel_pareja | 99.84 % | 99.68 % | 100 % | 99.73 % |
| minimum_jerk | 99.68 % | 99.35 % | 100 % | 100 % |
| mj_seno | 99.52 % | 99.04 % | 100 % | 99.73 % |
| bezier | 98.78 % | 97.63 % | 100 % | 99.89 % |
| motor (cabezas nunca vistas) | 99.36 % | 98.70 % | 100 % | — |
| calco U01 (trazos nunca vistos) | 99.35 % | 98.70 % | 100 % | — |
| **Total** | **99.17 %** (18 111 trazos) | | | **99.33 %** (3 905) |

- Controles (APROBADOS): los trazos humanos de prueba **espejados** siguen siendo "humanos" el 98.9 % de las veces y **girados 90°** el 99.0 %. O sea, el juez no se fija en la dirección o la forma, sino en el movimiento.
- `calificar` probado con `datos/procesado/eye.npz` (categoría que el juez nunca vio): 42 480 trazos, el juez cree humanos el **98.1 %**.
- Lo que más le cuesta: el trazo humano **suavizado y disfrazado** (93.6–96 %). Tiene la velocidad humana real; solo le falta el temblorcito. Es lo más parecido a lo que hará la mano.

## Lo que hay que saber (honesto)

- El 99 % es contra negativos **fáciles**: casi todos tienen velocidad pareja o por regla. En la hoja de ejemplos se ve: los de máquina son rojo parejo y los humanos frenan (azul) en las puntas. **Esto confirma T03: la velocidad es lo que más delata.**
- La pérdida bajó a 0.0014: el juez está **demasiado seguro** (da 0.00 o 1.00). Para calificar conviene usar la **fracción** de trazos que cree humanos, no la probabilidad media.
- El juez nunca ha visto una máquina que **aprende**. Por eso el examen (T06) lo **reentrena** con los trazos de la mano como negativos (`preparar --extra mano.npz`).
- No es la única prueba: también va `trazo_naturalidad.py` (nota 0–100) y la hoja a ciegas.

## La gráfica [MEDIDO] (`gpu_entrenamiento.csv`)

- 10 minutos, 31 épocas, 11 945 pasos. Temperatura máxima **74 °C**, consumo máximo **181 W**, nunca pidió enfriar.
- La memoria de la tarjeta llegó a 15.9 GB **de reserva** (el modelo es diminuto; PyTorch se aparta memoria con secuencias de largo variable). Ya puse un tope de 60 % (`set_per_process_memory_fraction`) para las próximas corridas; NO EJECUTADO todavía con ese tope.
- Al cerrarse, el proceso de entrenamiento sale con el código de Windows `0xC0000409` (3221226505) **después** de guardar bien el `.pt` (pasó en las 2 corridas, aun con `os._exit`). El `.pt` carga y evalúa bien. No se investigó más.

## Archivos

- `herramientas/trazo_juez.py`: todo (preparar, entrenar, evaluar, calificar).
- `datos_juez.npz` (67 MB, 121 502 trazos), `salida_preparar.txt` (cuántos de cada tipo).
- `juez.pt`: el juez vigente (paso 11 945).
- `evaluacion.json`, `hoja_ejemplos_juez.png` (4 ejemplos por tipo con la p del juez, color = velocidad), `curva_entrenamiento.png`.
- `gpu_prueba_corta.csv`, `gpu_entrenamiento.csv`, `gpu_evaluar.csv`, `gpu_calificar.csv`: el vigilante.

## Comandos (desde la raíz del estudio)

```
python -I herramientas/trazo_juez.py preparar
python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/juez/gpu_entrenamiento.csv --max-minutos 14 -- python -I herramientas/trazo_juez.py entrenar --minutos 10
python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/juez/gpu_evaluar.csv --max-minutos 8 -- python -I herramientas/trazo_juez.py evaluar
python -I herramientas/trazo_juez.py calificar <archivo.npz>
```

Para el examen de un nivel: `preparar --extra <trazos_de_la_mano.npz>` y volver a entrenar (sin `--continuar`).

## Ideas para después

1. Un negativo más difícil: camino humano con el **perfil de velocidad de otro trazo humano** (tiempo real, pero ajeno).
2. Calibrar al juez (que no dé solo 0 o 1), por ejemplo con "temperatura" sobre los dibujos de prueba.
3. Juzgar dibujos completos (orden, pausas entre trazos), no solo trazos sueltos: hará falta en el nivel 2.
