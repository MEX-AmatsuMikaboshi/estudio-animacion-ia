# Nivel 3 · Rasgos sueltos · intento 1 (Claude, 2026-11-28 12:20–12:50)

**Estado: examen FALLIDO en el juez** (las otras dos pruebas APROBADAS). Nada está aprobado: es propuesta para el usuario.

## Qué se hizo, en sencillo

- 8 rasgos de Quick, Draw!: ojo, nariz, oreja, boca, cara, hoja (de árbol), taza y luna.
- **De dónde sale la guía:** cada categoría se partió en dos mitades de personas distintas. De la mitad A se toma un dibujo, cada trazo se vuelve "perfecto" (simplificado, parejo y suavizado) y la **mano v7** lo vuelve a dibujar, con el orden y las pausas de esa persona. La mitad B son las personas del examen. [DECISIÓN DE DISEÑO: no hay planeador aprendido para rasgos; el orden y las pausas son los del modelo humano]
- La mano v7 **nunca vio estas categorías** al entrenar.
- Todo el dibujo se hizo en el procesador (`preparar.py`, 116 s). Solo el juez usó la GPU (2 corridas, 64 °C y 150 W de pico, con el vigilante).

## Números (`medicion.json`)

| Prueba | Meta | Resultado | Estado |
|---|---|---|---|
| Juez reentrenado contra la mano (exactitud balanceada por trazo) | ≤ 60 % | **74,5 %** (IC 95 %: 73,3–75,7) | FALLIDA |
| Naturalidad (`trazo_naturalidad.py`, 0–100) | ≥ 80 | **91,8** (personas: 97,6) | APROBADA |
| Error de forma (contra la guía) | ≤ 5 % | **1,52 %** (mediana 0,74 %; 26 de ~2 860 trazos > 10 %) | APROBADA |
| Lectura a ciegas de Claude (24 dibujos, 12 y 12) | ~12/24 = azar | **14/24** | (no es meta) |

Juez por rasgo: hoja 70,3 %, luna 70,8, ojo 73,8, nariz 75,0, cara 75,2, boca 75,3, oreja 78,5, taza 79,9.
Naturalidad por medida (la más floja): **temblor 79,8**, residuo de isocronía 84,2, ley de potencia 87,5.

## Lo que delata a la mano [MEDIDO: `medicion.json`, "dibujo_completo"]

- **Va demasiado rápido en los rasgos.** Velocidad media (unidades del dibujo por segundo, mediana persona → mano): nariz 1,02 → 1,34; oreja 1,00 → 1,47; boca 0,87 → 1,35; hoja 0,76 → 1,20; luna 1,34 → 1,79; taza 1,05 → 1,24. En ojo y cara va parejo. Por eso la oreja y la luna duran menos (3,6 → 2,6 s y 2,6 → 1,9 s).
- Tiembla menos que la persona (temblor 79,8), igual que en el nivel 2.
- Lo que sí sale como la persona: número de trazos, pausas entre trazos (KS 0,10–0,18) y la forma.
- A ojo (`hoja_mano.png`): la mayoría sigue bien la guía; unos pocos se descarrilan (una luna rellena de garabato se volvió maraña; dos hojas con una raya de más al final) o se quedan cortos (un ojo, una taza).

## Por qué creo que va rápido (hipótesis)

La mano aprendió la velocidad de líneas, garabatos y figuras sencillas. En rasgos la gente dibuja más despacio y con más cuidado. Los tiempos entre puntos que usa la mano salen de trazos de esas categorías, no de rasgos.

## Intento 2 (lo que voy a cambiar)

**Mano v8** = la v7 seguida con trazos de rasgos de la **mitad A** (nunca de las personas del examen), sin tocar la receta (metas quietas en 0). Así aprende la velocidad y el temblor de los rasgos. Luego el mismo examen con la v8, en `examen_intento2/`.

## Archivos y comandos (desde la raíz)

- `preparar.py` → `dibujos.npz`, `hoja_mano.png`, `hoja_humanos.png`:
  `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_3_rasgos/preparar.py`
- `examen.py` (juez: `entrenar [--continuar]` con el vigilante; `evaluar` y `hojas` en el procesador) → `juez_t08.pt`, `medicion.json`, `hoja_a_ciegas.png`, `hoja_rotulada.png`, `clave.json`.
- Salidas: `salida_preparar.txt`, `salida_juez_1.txt`, `salida_juez_2.txt`, `salida_evaluar.txt`, `gpu_juez.csv`, `gpu_juez_2.csv`, `lectura_ciega.txt`.
- Falta para cerrar T08: la mano dibujando **un ojo de los nuestros** (`pruebas/frente_U01/cambio_rasgos/`).

Datos: Google Creative Lab, *The Quick, Draw! Dataset* (raw), CC BY 4.0, https://github.com/googlecreativelab/quickdraw-dataset
