# T08 · Nivel 3, intento 4 (último): mano v8 grabada "como Quick, Draw!" — FALLIDO en el juez, pero el mejor del nivel

Fecha: 2026-11-28, 13:17–13:27 (Claude). Todo es propuesta; nada aprobado.

## Qué cambió

Lo mismo que el intento 2 (mano v8 c3 **sin** suavizar, mismas personas, modelos, guías y semillas), con un solo
cambio: los puntos de la mano se "graban" solo cuando la punta avanzó al menos **5 px** desde el último punto guardado
(el primero y el último siempre se quedan; los tiempos no cambian). Por qué: en las personas casi no hay pasos de 1 a
4 px y en la mano eran el 30 % (ver `../examen_intento3/RESULTADO.md`). [DECISIÓN DE DISEÑO]: se copia el aparato,
no se cambia la mano. Juez nuevo desde cero, misma receta (16 épocas, 2 corridas).

## Resultado (`medicion.json`)

| Medida | Intento 1 (v7) | Intento 2 (v8) | Intento 3 (v8 suavizada) | **Intento 4 (v8 grabada)** | Meta | Estado |
|---|---|---|---|---|---|---|
| Juez reentrenado | 74,5 % | 74,2 % | 94,2 % | **68,1 %** (IC 66,5–69,7) | ≤ 60 % | FALLIDA |
| Naturalidad | 91,8 | 94,2 | 93,6 | **94,5** (personas 96,9) | ≥ 80 | APROBADA |
| Error de forma | 1,52 % | 1,57 % | 1,42 % | **1,53 %** | ≤ 5 % | APROBADA |
| Claude a ciegas (24) | 14 | 14 | — | **14** (azar = 12) | — | — |

Por rasgo (juez): oreja 63,8 %, nariz 65,3, taza 67,3, ojo 67,4, cara 68,2, luna 68,6, hoja 70,7, boca 70,7.
El juez acierta a la mano 70,7 % y a las personas 65,6 %. Lo que más se aleja todavía en las medidas [MEDIDO]:
temblor 88,4 (personas 97,2) y "extremos contra centro" 92,3 (96,8).

## Qué significa, en sencillo

- La mano ya dibuja rasgos con forma y ritmo casi humanos; a simple vista no la distingo (14 de 24).
- Buena parte de lo que delataba a la mano en los niveles 1, 2 y 3 **no era la mano**, sino que Quick, Draw! guarda un
  punto cada ~5 px y la mano guardaba todos. Esto probablemente también le pasó a los exámenes de los niveles 1 y 2
  (sus manos nunca se grabaron así) → idea para T11: repetir esos exámenes con la misma "grabación".
- Lo que falta para el 60 %: el temblor fino (88 contra 97) y algo en el principio y el final del trazo.
- Como son 4 intentos fallidos, T08 queda en `[!]` y el usuario decide.

## Archivos y comandos (desde la raíz)

- `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento4/preparar.py`
- `python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento4/gpu_juez.csv -- python -I proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento4/examen.py entrenar [--continuar]`
- `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento4/examen.py evaluar`
- Salidas: `dibujos.npz`, `medicion.json`, `entrenamiento.json`, `juez_t08.pt`, `hoja_a_ciegas.png`, `hoja_rotulada.png`,
  `clave.json`, `lectura_ciega.txt`, `hoja_mano.png`, `hoja_humanos.png`, `salida_*.txt`, `gpu_juez*.csv` (64 °C y
  141 W máx.; el juez se cerró con 0xC0000409 después de guardar, normal).
- Revisión externa: NO pedida (solo se pide cuando el examen automático pasa).
