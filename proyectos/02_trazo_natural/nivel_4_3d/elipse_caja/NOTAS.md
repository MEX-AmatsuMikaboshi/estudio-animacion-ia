# T15 · Nivel 4a: la elipse y la caja (notas de trabajo)

Claude, 2026-11-28 16:14–16:46 (reloj de la PC). Nada de esto está aprobado: es propuesta. El examen (con su semilla) **todavía NO se corrió**; todo lo de abajo es **desarrollo** (semilla 15).

## El examen fijo

`criterio.md` (escrito antes de ver resultados): forma ≤ 2 %, perspectiva (aristas ≤ 2°, puntos de fuga ≤ 5°, abertura de elipses ± 5°), naturalidad ≥ 80 **contra diseñadores de OpenSketch**, juez ≤ 60 % y hoja a ciegas con revisión.

## Lo que se encontró (todo [MEDIDO], desarrollo, 8 elipses y 8 cajas)

| Mano y ajustes | Forma (peor dibujo) | Perspectiva | Naturalidad contra diseñadores |
|---|---|---|---|
| Diseñadores del control (lo que saca una persona) | — | — | **85,9** |
| v12 (Quick, Draw!) | 0,13–0,56 % | aristas ≤ 0,36°, fugas ≤ 0,8°, elipses ≤ 0,08° | 65,2 |
| v13 corrida 1 (5 min con diseñadores) | ≤ 0,61 % | igual de bien | 80,3 |
| v13 corrida 2 (10 min) | — | — | 81,9 |
| v13 c2 + pausas de diseñador | — | — | 84,0 |
| **v13 c2 + pausas + duración de diseñador** | **≤ 0,49 %** | igual de bien | **87,1** (elipses 85,0; cajas 85,7) |

Archivos: `desarrollo.json` (v12), `desarrollo_v13_c1.json`, `desarrollo_v13.json` (c2), `desarrollo_v13_pausas_os.json`, `desarrollo_v13_pausas_os_dur_os.json`; hojas `desarrollo_hoja*.png`.

### Qué delataba a la mano v12 (aprendida de garabatos con ratón)
- El diseñador **arranca lento y termina rápido**: levanta el lápiz en movimiento (velocidad al final 1,16 de la media; la v12, 0,11, porque frena). Su punto más rápido va al 75 % del trazo (v12: 45 %). Tiene un ganchito al empezar (23°; v12: 4°).
- La mano v13 (la v8 que siguió aprendiendo 10 min solo con trazos de diseñadores de la referencia) aprendió eso: velocidad al inicio 97 → 90, al final 33 → 86, punto más rápido 47 → 89.

### El temblor de más no era de la mano
- `diagnostico_temblor.py` → `diagnostico_temblor.json`: la v13 redibujando 300 trazos de diseñadores con la duración real tiembla 0,0070 contra 0,0057 del diseñador (casi igual).
- `diagnostico_duracion.py` → `diagnostico_duracion.json`: el planeador ponía una velocidad fija y los trazos iban **3 veces más rápido** que los del diseñador en la construcción (1,64 contra 0,56 lados por segundo) y 1,7 veces en el contorno. Arreglo: la duración de cada trazo sale de la relación largo → duración de los diseñadores de la referencia, por tipo (`comun.modelo_duracion`, `ajustar_duraciones`): construcción log(dur) = 0,279 · log(largo) − 0,946 (dispersión 0,60); contorno 0,356 y −0,644 (0,63). Con eso el temblor pasó de 55 a 90.
- Las pausas entre trazos ahora son las de los diseñadores (mediana 886 ms; 25–75 %: 312–2711 ms) en vez de las de Quick, Draw!.

## La gráfica (OJO)
- Corridas 1 y 2 de la v13: 5 min cada una, temperatura máxima 70 y 72 °C, consumo casi siempre 60–120 W, pero **picos de 215–216 W** (`gpu_entreno_v13.csv`, `gpu_entreno_v13_c2.csv`). La prueba del modo suave de las 11:30 tuvo 139 W de pico.
- Sospecha: con tan pocos datos cada "época" dura ~1 s y la parte de vigilar (lotes de 256) no pasaba por el freno. En la corrida 2 ya pasa por el freno y el pico siguió en 215 W: la sospecha **no se confirmó**. No hice más corridas.

## Comandos (desde la raíz; todo en el procesador salvo el entrenamiento)
```
python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py herramientas/trazo_mano_v13.py preparar
python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/gpu_entreno_v13.csv -- python -I herramientas/trazo_mano_v13.py entrenar --minutos 4.3 --continuar
python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/desarrollo.py v13 pausas_os dur_os
```
`desarrollo.py` sin argumentos usa la v12. La mano buena es `mano_v13_c2.pt` (copia fija; `mano_v13.pt` sigue cambiando si se entrena más).
