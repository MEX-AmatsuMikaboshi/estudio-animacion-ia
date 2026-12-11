# Nivel 2, intento 3 — FALLIDO en validación (examen NO EJECUTADO)

Claude, 2026-11-28 11:53–12:02. **Nada está aprobado.**

## Qué se probó

La **mano v6** (`herramientas/trazo_mano_v6.py`, `nivel_2_figuras/mano_v6.pt`, paso 63 615): la misma red y los mismos datos que la v5, pero al aprender, los **últimos 6 pasos de cada trazo pesan 4 veces más** [DECISIÓN DE DISEÑO]. La idea salió del diagnóstico del intento 1: el juez se delata sobre todo en los 3 últimos puntos (`../examen/donde_mira.json`).

Una corrida de 5 min en modo suave (71 °C máx.; lecturas de 65 a 148 W, **pico instantáneo de 196 W**; `../gpu_entreno_v6.csv`).

## Validación (`validar_v6.py` → `validar_v6.json`; 200 figuras con los mismos planes; personas del grupo "validacion")

| Medida | Personas | Mano v5 | Mano v6 |
|---|---|---|---|
| Giro entre pasos (mediana) | 0,084 rad | 0,121 | 0,119 |
| Se queda quieta al final | 31 % | 17 % | **14 %** (peor) |
| Duración del trazo (mediana) | 1 543 ms | 1 387 | 1 243 |
| Naturalidad | 93,8 | 88,2 | **85,1** (peor) |
| Forma (error medio) | — | 1,24 % | 0,79 % (mejor) |
| Trazos con error > 10 % | — | 8 | 2 (mejor) |
| El juez del intento 1 la llama "mano" | (16 % de las personas) | 63,2 % | 63,6 % (igual) |

**FALLIDA**: con 5 min de práctica, pesar el final no le enseña a terminar como la persona; solo la vuelve un poco más fiel a la guía. Por eso no se abrió el examen (no tiene caso gastar personas nuevas).

## Hipótesis para el intento 4 (la más concreta)

"Quedarse quieta en el último punto" es, en buena parte, cosa del **aparato**: Quick, Draw! anota un punto repetido (mismo píxel, más tiempo) cuando el dedo se detiene antes de soltar. Pero al preparar los datos de la mano (`trazo_mano.preparar` y `trazo_mano_v5.preparar`) a cada punto se le suma un ruido de ±0,5 píxel (`rng.uniform(-0.5, 0.5)`), así que **la mano nunca ve un paso exactamente quieto**: ve un pasito al azar. Por eso no lo puede aprender, pese lo que pese el final.
- Experimento que lo puede descartar (CPU, sin entrenar): contar en `datos_mano_v5.npz` cuántas metas del último paso tienen desplazamiento < 0,5 px antes y después del ruido.
- Si se confirma: preparar los datos **sin ruido en los pasos de desplazamiento cero** (dejar el ruido solo en los que se mueven) y seguir desde la v5. Ojo: en T06 (intento 3) quitar TODO el ruido dejó los pasos demasiado parejos; aquí solo se quitaría en los pasos quietos.

## Comandos (desde la raíz)

- Entrenar (GPU, 5 min por corrida): `python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_2_figuras/gpu_entreno_v6.csv -- python -I herramientas/trazo_mano_v6.py entrenar --minutos 4.3 --continuar`
- Validar (CPU, 1 min): `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_2_figuras/examen_intento3/validar_v6.py`
