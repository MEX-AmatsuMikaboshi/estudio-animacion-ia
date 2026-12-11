# Examen del nivel 2, intento 2 — FALLIDO en el juez

Claude, 2026-11-28 11:48–11:56. **Nada está aprobado: todo es propuesta.**

Igual que el intento 1 (`../examen/RESULTADO.md`), con un solo cambio en la mano: **temperatura 0,7** (menos azar en cada paso), y personas nuevas (se excluyeron las del intento 1 y las de las hojas).

| Prueba | Meta | Intento 1 (temp. 1,0) | Intento 2 (temp. 0,7) | Estado |
|---|---|---|---|---|
| Juez reentrenado (por trazo, balanceada) | ≤ 60 % | 69,6 % (67,2–71,9) | **72,2 %** (69,6–74,6) | **FALLIDA** |
| Naturalidad | ≥ 80 | 90,8 (personas 94,5) | **91,0** (personas 96,2) | APROBADA |
| Forma (error medio) | ≤ 5 % | 0,98 % | **0,72 %** | APROBADA |
| Lectura a ciegas de Claude (24) | — | 12/24 (azar) | **16/24** | — |

Por figura (juez): círculo 71,5 %, cuadrado 71,5 %, triángulo 72,3 %, hexágono 69,6 %, estrella 76,5 %.

**Conclusión:** bajar la temperatura **no sirve**. La mano sale más limpia y pareja, y eso la delata más (a Claude a simple vista también: 16 de 24). Se descarta este camino. [MEDIDO]

## Qué mira el juez (experimento de diagnóstico, `../examen/donde_mira.py` → `donde_mira.json`)

Con el juez del intento 1, cambiando una sola cosa en los trazos del examen:

| Cambio | Exactitud del juez |
|---|---|
| Ninguno | 69,9 % |
| A la mano se le agrega "quedarse quieta al final" hasta el 32 % humano | 68,0 % (−1,9) |
| A todos se les quitan los **3 últimos puntos** | **63,7 % (−6,2)** |
| A todos se les quitan los 3 primeros puntos | 68,2 % (−1,7) |

**El final del trazo es lo que más la delata** (no solo quedarse quieta: cómo frena y suelta en los últimos puntos). El inicio, poco.

## Intento 3 (siguiente vuelta)

Mano v6 = la v5 que sigue aprendiendo con **más peso en los últimos pasos de cada trazo** (cómo frena, el último intervalo y quedarse quieta), para que aprenda a terminar como la persona. Volver a medir con `diagnostico.py` y `donde_mira.py` en validación antes de abrir el examen.

## Comandos (desde la raíz)

- Preparar (CPU, 30 s): `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_2_figuras/examen_intento2/preparar.py`
- Juez (GPU, 2 min, 59 °C máx.): `python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_2_figuras/examen_intento2/gpu_juez.csv -- python -I proyectos/02_trazo_natural/nivel_2_figuras/examen_intento2/examen.py entrenar --continuar`
- Evaluar (CPU): `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_2_figuras/examen_intento2/examen.py evaluar`
