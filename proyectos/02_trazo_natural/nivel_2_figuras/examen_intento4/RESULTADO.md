# Nivel 2, intento 4 (el último): FALLIDO en el juez

Claude, 2026-11-28 12:02–12:14. **Nada está aprobado; todo es propuesta para el usuario.**

## Qué se probó y por qué

1. **Se confirmó la hipótesis del intento 3** (CPU, sin entrenar; `ruido_quieto.py` → `ruido_quieto.json`) [MEDIDO]:
   - En Quick, Draw! el **37,9 %** de los trazos termina con el dedo quieto (el último punto se repite en el mismo píxel).
   - Al preparar los datos se le suma a cada punto un ruido de ±0,5 píxel. Con eso, la meta del último paso mide < 0,05 px en solo el **0,3 %** de los trazos. Si la mano copiara esas metas a la perfección, quedaría quieta al final el **18 %**; la mano v5 lo hacía el 16–17 %.
   - Sin ruido en los pasos quietos, la simulación da **39 %**. En resumen, la mano aprendía bien lo que le enseñábamos, pero le enseñábamos mal.
2. **Mano v7** (`herramientas/trazo_mano_v7.py`, `nivel_2_figuras/mano_v7.pt`, paso 63 713): es la v5 con un solo cambio. Los pasos donde la persona no se movió valen 0 exacto (35 082 últimos pasos). Todo lo demás conserva su ruido [DECISIÓN DE DISEÑO]. Se entrenó una corrida de 5 min en modo suave (72 °C máx.; pico instantáneo de 178 W; `../gpu_entreno_v7.csv`).

## Validación (`validar_v7.py` → `validar_v7.json`; mismos 200 planes; personas del grupo "validacion")

| Medida | Personas | Mano v5 | Mano v7 |
|---|---|---|---|
| Se queda quieta al final | 31 % | 17 % | **36 %** ✔ |
| Giro entre pasos (mediana) | 0,084 rad | 0,121 | 0,111 (mejor) |
| Duración del trazo (mediana) | 1 543 ms | 1 387 | 1 488 (mejor) |
| Naturalidad | 93,8 | 88,2 | 88,4 (igual) |
| Forma (error medio) | — | 1,24 % | 0,81 % (mejor) |
| El juez del intento 1 la llama "mano" | — | 63 % | **54 %** (mejor) |

APROBADA en validación, así que se abrió el examen con **personas nuevas** (sin las de las hojas ni las de los intentos 1 y 2).

## Examen (`preparar.py`, `examen.py`; juez entrenado desde cero contra la v7, `medicion.json`)

| Prueba | Meta | Intento 1 (v5) | **Intento 4 (v7)** | Estado |
|---|---|---|---|---|
| Juez reentrenado (exactitud balanceada) | ≤ 60 % | 69,6 % | **69,0 %** (IC 95 %: 66,4–71,4) | **FALLIDA** |
| Naturalidad (`trazo_naturalidad.py`) | ≥ 80 | 90,8 | **91,5** (personas 95,0) | APROBADA |
| Forma (error medio) | ≤ 5 % | 0,98 % | **0,76 %** | APROBADA |
| Claude a ciegas (24 dibujos) | ~50 % | 12/24 | **6/24** (ver abajo) | — |

Por figura, el juez acierta: círculo **57,9 %** (ya pasaría), hexágono 67,8 %, cuadrado 68,7 %, triángulo 72,8 % y estrella 76,6 %. El juez reconoce a la persona el 80,5 % de las veces y a la mano solo el 57,5 %. La mano engaña al juez en 4 de cada 10 trazos, pero la persona "se nota" humana.

**Lectura de Claude a ciegas** (`lectura_ciega.txt`): acerté 6 de 24, peor que el azar, porque mi pista estaba al revés. El **temblor fino en los lados largos era de las personas** (dibujan con ratón o con el dedo) y la mano v7 sale **más lisa**. Si hubiera invertido todas mis respuestas, habría acertado 18 de 24. Esto es información nueva: a la mano ya no le falta "quedarse quieta", **le falta temblar como la persona en los tramos rectos y largos**, y le cuestan más las figuras con esquinas (estrella y triángulo).

## Conclusión

El intento 4 arregló justo lo que buscaba (quedarse quieta al final: de 17 % a 36 %; el juez viejo bajó de 63 % a 54 %). Pero el juez **reentrenado** encuentra otras pistas y se queda en 69 %. Como fue el **cuarto intento fallido**, T07 pasa a `[!]` (regla del bucle) y se sigue con el nivel 3 usando la **mano v7**, que mejora a la v5 en todo lo medido. El usuario decide.

## Ideas para después (sin probar)
- El temblor en los tramos largos y rectos (hipótesis: el ruido de ±0,5 px también "alisa" el temblor real de 1 px, y la mano lo aprende como ruido blanco, no como el escalón de píxel de un ratón). Experimento que lo puede descartar: medir con `trazo_medidas` el temblor de las personas y de la v7 en los lados rectos del cuadrado.
- Esquinas: estrella y triángulo son las peores; mirar qué hace la persona en la punta (frena, se pasa, levanta).

## Comandos (desde la raíz)
- Comprobar el ruido (CPU): `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_2_figuras/examen_intento4/ruido_quieto.py`
- Entrenar la v7 (GPU, 5 min por corrida): `python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_2_figuras/gpu_entreno_v7.csv -- python -I herramientas/trazo_mano_v7.py entrenar --minutos 4.3 --continuar`
- Validar (CPU): `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_2_figuras/examen_intento4/validar_v7.py`
- Dibujos del examen (CPU): `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_2_figuras/examen_intento4/preparar.py`
- Juez (GPU): `python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_2_figuras/examen_intento4/gpu_juez.csv -- python -I proyectos/02_trazo_natural/nivel_2_figuras/examen_intento4/examen.py entrenar`
- Evaluar (CPU): `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_2_figuras/examen_intento4/examen.py evaluar`

El juez se cerró con 0xC0000409 después de guardar, igual que en los intentos anteriores (63 °C, 129 W de pico).
