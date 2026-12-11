# T08 · Nivel 3 (rasgos sueltos) · Intento 2 · FALLIDO en el juez

Fecha: 2026-11-28, 12:28–13:05 · Claude. **Nada de esto está aprobado: es propuesta para el usuario.**

## Qué se cambió

- **Mano v8** (`herramientas/trazo_mano_v8.py`): la misma red de la v7 (y su arreglo de los pasos quietos), que siguió
  aprendiendo con los datos de la v5 **más 42 419 trazos humanos de los 8 rasgos** (5 000 por rasgo para aprender y
  300 para vigilar). [DECISIÓN DE DISEÑO]
- Para no hacer trampa: se quitaron las personas del examen 1 y el resto se partió con una regla fija (md5 del número
  de dibujo): cubetas 0–5 = práctica de la v8; cubetas 6–9 = reserva, de donde salen **personas y modelos del examen 2**
  (la v8 no vio a ninguno).
- 3 corridas de 5 min con el vigilante en modo suave (pasos 63 713 → 88 846). Se usa la **corrida 3**
  (`nivel_3_rasgos/mano_v8_c3.pt`), escogida por la validación.

## Validación (en el procesador; 60 modelos de la reserva por rasgo; personas = grupo "validacion" del examen 1)

[MEDIDO: `validar_v8.py` → `validar_v8_c2_c3.json`; la corrida 1 está en `salida_validar_v8_c1.txt`]

| | persona | v7 | v8 c1 | v8 c2 | v8 c3 |
|---|---|---|---|---|---|
| velocidad media (mediana) | 1,07 | 1,31 | 1,04 | 1,27 | 1,16 |
| temblor (nota) | 96,2 | 77,8 | 92,3 | 84,4 | 86,8 |
| naturalidad | 97,5 | 91,1 | 93,8 | 92,8 | 93,4 |
| giro entre pasos (rad) | 0,115 | 0,165 | 0,165 | 0,167 | 0,170 |
| quieta al final | 36,5 % | 39,3 % | 32,0 % | 32,2 % | 31,1 % |
| el juez del examen 1 la llama persona | 73,7 % | 25,3 % | 27,4 % | 29,4 % | 29,3 % |

Ojo: la velocidad cambia bastante de una corrida a otra (la c1 se sobrescribió y no se pudo usar). Ahora cada corrida
se guarda aparte (`mano_v8_c2.pt`, `mano_v8_c3.pt`).

## Examen (juez desde cero, misma receta y semilla que el intento 1; 460 personas y 460 de la mano por rasgo)

[MEDIDO: `examen.py evaluar` → `medicion.json`]

| | intento 1 (v7) | intento 2 (v8 c3) | meta |
|---|---|---|---|
| **juez (exactitud balanceada)** | 74,5 % (73,3–75,7) | **74,2 % (72,9–75,5)** | ≤ 60 % → **FALLIDA** |
| naturalidad de la mano | 91,8 | **94,2** (personas 96,9) | ≥ 80 → APROBADA |
| error de forma | 1,52 % | 1,57 % | ≤ 5 % → APROBADA |
| temblor (nota) | 79,8 | 87,6 | — |
| lectura a ciegas de Claude | 14/24 | 14/24 (azar) | — |

Velocidad media por rasgo, persona contra mano (mediana): ojo 0,99/1,09 · nariz 0,99/1,23 · oreja 1,08/1,23 ·
boca 0,88/1,08 · cara 1,18/1,06 · hoja 0,89/1,05 · taza 1,14/1,20 · luna 1,33/1,53. Antes la mano iba 30–55 % más
rápido; ahora 5–24 %.

Juez por rasgo: ojo 71,8 · nariz 77,6 · oreja 77,1 · boca 76,5 · cara 72,9 · hoja 71,5 · taza 77,4 · luna 74,9.

## Qué quiere decir

- La v8 **se mueve más como la persona** (velocidad y temblor mucho mejores, naturalidad 94,2), pero el juez la
  sigue reconociendo igual (74 %). Así que **la velocidad no era lo que usaba el juez**.
- Lo único que no se movió en ninguna versión es el **giro entre pasos**: la mano cambia de dirección de un punto al
  siguiente más que la persona (0,17 contra 0,115 rad). Pasó igual en el nivel 1 (0,134 contra 0,095) y en el 2
  (0,111 contra 0,084). Es el sospechoso número uno. [MEDIDO, sin comprobar todavía que el juez lo use]
- Hoja a ciegas: `hoja_a_ciegas.png` (clave en `clave.json`, rotulada en `hoja_rotulada.png`). A ojo casi no se
  distinguen (14/24).

## Siguiente (intento 3, un experimento distinto: ya fallaron dos con la misma idea de "más datos")

1. En CPU, sin entrenar: comprobar si el giro es la pista. Tomar los trazos de la mano del examen 2, suavizar solo la
   dirección a escala de 1 píxel (antes de pasar a píxeles) hasta que el giro quede como el de la persona, y ver si el
   juez de este examen (`juez_t08.pt` de esta carpeta) baja. Si baja mucho: el giro es la pista.
2. Si lo es, la mano v9: atacar el giro en el entrenamiento (el ruido de ±0,5 px de las metas es el candidato: mete
   cambios de dirección que la persona no tiene; probar un ruido que sigue la dirección del trazo en vez de ruido
   redondo). Si no lo es, buscar con `donde_mira` en qué parte del trazo se fija el juez.

## Archivos

`herramientas/trazo_mano_v8.py`; en `nivel_3_rasgos/`: `datos_mano_v8.npz`, `mano_v8.pt` (= c3), `mano_v8_c2.pt`,
`mano_v8_c3.pt`, `salida_preparar_v8.txt`, `salida_entrenar_v8_c1..c3.txt`, `gpu_entreno_v8_c1..c3.csv`; en esta
carpeta: `validar_v8.py`, `validar_v8.json` (c2), `validar_v8_c2.json`, `validar_v8_c2_c3.json`, `preparar.py`,
`examen.py`, `dibujos.npz`, `hoja_mano.png`, `hoja_humanos.png`, `hoja_a_ciegas.png`, `hoja_rotulada.png`,
`clave.json`, `lectura_ciega.txt`, `juez_t08.pt`, `ultimo.pt`, `entrenamiento.json`, `medicion.json`, salidas y CSV.

Comandos (desde la raíz):
```
python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py herramientas/trazo_mano_v8.py preparar
python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_3_rasgos/gpu_entreno_v8_cN.csv -- python -I herramientas/trazo_mano_v8.py entrenar --minutos 4.3 --continuar
python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento2/validar_v8.py c2=proyectos/02_trazo_natural/nivel_3_rasgos/mano_v8_c2.pt c3=proyectos/02_trazo_natural/nivel_3_rasgos/mano_v8_c3.pt
python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento2/preparar.py
python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento2/gpu_juez.csv -- python -I proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento2/examen.py entrenar [--continuar]
python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento2/examen.py evaluar
```

GPU [MEDIDO, CSV del vigilante]: mano 69–72 °C, picos instantáneos de 194, 202 y 203 W (el freno mantiene el
promedio, pero los picos siguen pasando de 120 W); juez 62–66 °C, 126–152 W.
