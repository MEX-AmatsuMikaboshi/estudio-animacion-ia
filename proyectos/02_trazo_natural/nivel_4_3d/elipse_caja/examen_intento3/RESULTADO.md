# T15 · Examen del nivel 4a (elipse y caja), intento 3: FALLIDO

Claude, 2026-11-28, de 17:36 a 18:20 (reloj de la PC). El criterio no cambia: es el de `../criterio.md`.

## Qué cambió respecto del intento 2

1. **Mano v14** (`herramientas/trazo_mano_v14.py`). Parte de la v13 c2 y siguió aprendiendo con los mismos trazos de diseñador de la referencia, pero **sin borrar los puntos que tienen la hora repetida**. `trazo_medidas.limpiar` borraba ese 23 % de los intervalos. Se entrenaron 4 corridas de 5 min por el vigilante. Por error, la GPU sí se usó (ver "Gráfica"). Se eligió la **c3** por el desarrollo, antes del examen.
2. **Repasos medidos** (`../medir_repasos.py` → `../medir_repasos.json`, [MEDIDO]). En la referencia, el **45,8 %** de los trazos de contorno repasa uno anterior: ≥ 70 % de sus puntos quedan a ≤ 3 px. Con 2 px da 33,6 % y con 5 px, 58,6 %. Por persona va de 30 % a 61 %. El planeador pasó de 0,15 repasos por trazo (cifra supuesta) a **0,85** (= 0,458 / 0,542).

Lo demás es igual que en el intento 2: semilla 1515, semillas de mano 5000, planeador v2 y hoja a ciegas con el mismo recorte.

## Desarrollo (no es el examen): `../diagnostico_v14_*.json`, semilla 15

| mano | puntos por trazo (mediana) | ms entre puntos (mediana) | paso / trazo (mediana) | naturalidad |
|---|---|---|---|---|
| v13 c2 (la de antes) | 16 | 9,4 | 3,0 % | 87,4 |
| v14 c1 | 16 | 7,8 | 3,1 % | 85,5 |
| v14 c2 | 18 | 5,7 | 2,2 % | 86,0 |
| **v14 c3 (elegida)** | **19** | **5,8** | **2,4 %** | **86,4** |
| v14 c4 | 15 | 5,8 | 2,4 % | 84,5 |
| diseñadores del control | 42 | 4,6 | 0,36 % | 85,9 |

- La v14 va al ritmo de la tableta: entre puntos pasan 5,8 ms, cerca de los 4,6 del diseñador. Pero sigue poniendo **la mitad de puntos por trazo**, con pasos ~6 veces más largos respecto del trazo. Desde la c2 ya no mejora.
- Probé cambiar la escala de la mano (`--escala 1.4` y `0.25`). No sirve: con trazos más largos, la mano da pasos más largos y no más puntos (17 puntos con la escala 0,25), y la naturalidad baja a 80,5. Conclusión: la mano tiene ~15–20 puntos por trazo casi fijos. Eso lo heredó de Quick, Draw! (la v8 de la que parte); seguir entrenando con datos de diseñador no se lo quita.

## Examen (`examen.json`, `salida_examen.txt`, mano v14 c3)

| prueba | resultado | meta | estado |
|---|---|---|---|
| 1 forma | media 0,70 %, peor 1,92 % | ≤ 2 % / ≤ 5 % | APROBADA |
| 2a aristas | 0,64° (477 aristas) | ≤ 2° | APROBADA |
| 2b fugas | 100 % de 72 familias ≤ 5° | ≥ 90 % | APROBADA |
| 2c elipses | 100 % ± 5° (peor 1,5°) | ≥ 90 % | APROBADA |
| 3 naturalidad | 86,0 (elipses 86,7; cajas 84,7); diseñador 85,9 | ≥ 80 | APROBADA |
| 4 juez (CPU, 4 épocas, `../juez_cpu_intento3.json`) | **85,6 %** (humanos 79,7 %, mano 91,5 %) | ≤ 60 % | **FALLIDA** |
| 5 hoja a ciegas | Claude **24/24** (`apuesta_claude.json`, hecha antes de abrir `clave.json`) | ~ azar | **FALLIDA** |

Comandos (desde la raíz):
```
python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/examen_intento3.py
python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/juez_cpu.py --planeador v2 --mano v14 --pt mano_v14_c3.pt --prob-repaso 0.85 --cache trazos_mano_juez_v3.npz --epocas 4 --sufijo _intento3
```

## Lo que aprendí

- **El juez no se movió** (85,3 % → 85,6 %), aunque mejoró el ritmo entre puntos y los repasos quedaron medidos. Es el mismo intento por segunda vez sin información nueva. Según la metodología, toca **cambiar de experimento**, no darle más vueltas a la v13.
- La pista que queda es **cuántos puntos pone la mano dentro de cada trazo**: 19 contra 42 del diseñador, con pasos 6 veces más largos. El juez ve cada trazo normalizado a su tamaño, así que esa diferencia salta a la vista.
- **La hoja a ciegas no mide el trazo, sino el contenido.** Los recortes de la mano son una elipse o una esquina de caja. Los del diseñador son pedazos de objetos complicados (cafeteras, ratones, mangos), con curvas libres y mucha construcción. Así acerté los 24 sin ver el trazo. El criterio no se baja; le dejo la pregunta al usuario.
- Visto a ojo (`examen_hoja_mano.png`): la forma está muy bien y la construcción se ve suelta. Con 0,85 repasos por trazo, los repasos parecen **rayitas cortas pegadas al contorno**; los del diseñador son pasadas largas encimadas.

## Gráfica

`cpu.py` no escondió la GPU cuando el entrenamiento iba por el vigilante. La tarjeta trabajó al 50–84 % de uso, y las muestras dieron ≤ 128 W y 68–71 °C. El vigilante marca picos de 152–174 W, aunque el tope de 120 W está puesto (lo confirmó al arrancar). Desde las 17:40 está permitido (el usuario puso `nvidia-smi -pl 120`), pero los picos pasan del tope: queda anotado en `REVISAR_EN_LA_MANANA.md`.

## Intento 4 (propuesta)

Mano v15 **desde cero** (misma red), solo con trazos de diseñador al ritmo de la tableta, sin Quick, Draw!. Así se ve si los ~40 puntos por trazo salen solos. Si en desarrollo da ≥ 30 puntos por trazo con naturalidad ≥ 80, se hace el examen en `examen_intento4/` con la semilla 1515. Repasos como pasadas largas (≥ 60 % del trazo). Para la hoja a ciegas, la decisión es del usuario.
