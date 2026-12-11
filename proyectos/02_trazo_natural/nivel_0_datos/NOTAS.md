# Nivel 0 · Los datos humanos, sus medidas y el vigilante de la gráfica (T02)

Hecho por Claude el 2026-11-28, de 02:08 a 02:25. **Todo es propuesta: nada está aprobado.**

## Qué hay aquí (lo primero que conviene abrir)

1. `hoja_40_trazos_humanos.png`: 40 trazos humanos sueltos de las 18 categorías. El punto verde marca dónde empieza el trazo. Qué celda es cada uno: `hoja_40_trazos_humanos.json`.
2. `hoja_40_trazos_humanos_velocidad.png`: los mismos trazos, coloreados por velocidad (azul = lento, rojo = rápido). Se ve que **las esquinas y las puntas van en azul** (la mano frena) y los tramos rectos en rojo.
3. `tira_dibujandose.png`: una carita feliz humana dibujándose en 10 cuadros (3.4 s). La persona hizo primero los ojos, luego la boca y al final el contorno, que empezó arriba a la izquierda y cerró pasándose un poquito.
4. `medidas_humanas.json`: todas las medidas por categoría (5 000 dibujos por categoría y una mezcla de todas).

## Comandos (cada uno regenera su resultado)

| Qué | Comando (desde la raíz del estudio) | Tarda |
|---|---|---|
| Leer Quick, Draw! y guardar los `.npz` | `python -I herramientas/trazo_datos.py` | ~3 min |
| Medir a los humanos | `python -I herramientas/trazo_medidas.py --por-categoria 5000 --semilla 0` | ~3 min |
| Hojas y tira | `python -I herramientas/trazo_hoja.py` | ~10 s |
| Prueba de la GPU con el vigilante | `python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_0_datos/prueba_gpu_vigilante.csv -- python -I proyectos/02_trazo_natural/nivel_0_datos/prueba_gpu.py --segundos 60` | ~1 min |

Salida del lector: `salida_trazo_datos.txt`. Los `.npz` están en `datos/procesado/<categoria>.npz` (el formato se explica al principio de `herramientas/trazo_datos.py`; para abrirlos: `trazo_datos.Conjunto("circle")`).

**Fuente de los datos:** Google Creative Lab, *The Quick, Draw! Dataset* (formato raw, con tiempo), https://github.com/googlecreativelab/quickdraw-dataset, licencia CC BY 4.0. Solo los dibujos con `recognized: true`. Son garabatos de 20 segundos hechos con **ratón o con el dedo**: sirven para el **movimiento** de la mano, no para el estilo artístico.

## Los datos

- 18 categorías, **251 976 dibujos humanos**, 542 589 trazos y 26.3 millones de puntos (ver `salida_trazo_datos.txt`).
- Normalización: el lado mayor de cada dibujo mide 1 y su centro queda en (0, 0); **y crece hacia abajo**, como en la pantalla. El tiempo va en milisegundos desde el primer punto del dibujo, así se conservan las pausas entre trazos. Se guarda la escala original en píxeles.
- **¿Cada cuánto se guarda un punto? [MEDIDO]** La mediana es de **16 a 17 ms (unos 60 puntos por segundo)**, con picos en 8, 16 y 33 ms (son los cuadros de la pantalla del navegador). El 5 % de los intervalos pasa de 48 ms y el 1 % de 112 ms (la persona se detiene y no se guardan puntos). Con 60 Hz se podría ver un temblor de 8 a 12 Hz, pero el muestreo es irregular y las coordenadas son píxeles enteros (ver R5).

## Lo que medimos en los humanos [MEDIDO con `herramientas/trazo_medidas.py`]

Las medidas son medianas de todas las categorías mezcladas (600 dibujos de cada una), salvo que se diga otra cosa. Velocidad "relativa" 1 = la velocidad media de ese mismo trazo. Los rasgos R1–R14 vienen de `investigacion/14_trazo_natural/que_hace_natural_un_trazo.md`.

| Rasgo | Resultado humano | Qué quiere decir |
|---|---|---|
| R1 velocidad en campana | Perfil medio en 10 tramos de tiempo: **0.74, 1.00, 1.15, 1.24, 1.27, 1.23, 1.13, 0.99, 0.79, 0.47**. Extremos contra centro: mediana 0.43 (línea 0.13; cuadrado 0.82, porque frena en cada esquina). | Sí hay campana: arranca a ~¾ de la media, llega al máximo a la mitad y **termina más lento de lo que empezó** (0.47). Una máquina "pareja" da 1.0 en todos los tramos. |
| R2 ley de potencia (frenar en curvas) | Pendiente de log(velocidad) contra log(curvatura): mediana **−0.22** en todas; **−0.31 a −0.33** en línea, zigzag, triángulo y estrella. R² mediano 0.24 (en círculos solo 0.16, porque un círculo tiene casi la misma curvatura en todo el trazo y no hay rango para medir). | Muy cerca del −1/3 de Lacquaniti et al. 1983 en los trazos con esquinas o cambios de curva. |
| R3 isocronía | Pendiente de log(duración) contra log(largo): **0.68** (todas). En línea 0.35; en hexágono y octágono 1.17. | Menor que 1: los trazos largos se hacen más rápido (sí hay isocronía), salvo en los polígonos de muchos lados, donde cada esquina suma tiempo. |
| R4 impulsos | Picos de velocidad por trazo: mediana 2 (línea 1, cuadrado 4, estrella y zigzag 5). | Una curva larga son varios empujones, uno por tramo o esquina. |
| R5 temblor | Parte de la energía del "residuo" (la diferencia entre el trazo y su versión suavizada) que cae entre 7 y 12 Hz: mediana 0.12. Si el ruido fuera parejo daría ~0.18. Tamaño del residuo: 1.3 % del dibujo. | **No se ve un pico de temblor fisiológico** en estos datos. Era de esperar con ratón o dedo, a 60 Hz irregulares y en píxeles enteros. El "temblor" de Quick, Draw! es más bien irregularidad lenta. **Conclusión provisional:** la mano no debe agregar un temblor de 8 a 12 Hz; debe aprender la irregularidad que sí trae el dato. |
| R6 entrada y salida | Velocidad del primer 10 %: 0.54; del último 10 %: 0.29. Ganchito (cuánto gira la punta de más): mediana 12° al inicio y 13° al final; el 5 % de los trazos pasa de 58° al inicio y de 93° al final. | Se empieza lento y se termina **más** lento. La mitad de los trazos tiene un ganchito de 12° o más en cada punta, así que el ganchito **sí existe** (era [SIN VERIFICAR]; ahora es [MEDIDO] en Quick, Draw!). Ojo: si el trazo tiene una esquina cerca de la punta, la esquina se cuenta como gancho (por eso el cuadrado da 19°). |
| R7 frenar al apuntar | Velocidad del último 10 % en trazos que cierran (vuelven a su inicio): 0.38. En trazos abiertos: 0.23. | **Salió al revés de lo esperado**: los trazos que cierran **no** frenan más al final. Explicación probable: al cerrar la gente se pasa del inicio sin detenerse (ver R8) y no "apunta". En estos garabatos rápidos la ley de Fitts no se nota en el cierre. |
| R8 cierres imperfectos | En círculos de un trazo, el hueco entre el inicio y el final es **9 % del tamaño** (la mitad de los círculos está entre 4.5 % y 17 %). El 59 % se pasa de 360° (traslape); el resto se queda corto. En cuadrados el hueco es de 6 % y solo el 13 % se pasa. | Nunca cierran exacto. En los círculos hay casi tantos que se pasan como que no llegan. |
| R9 esquinas | En la esquina, la velocidad baja a **12 % – 16 %** de la mediana del trazo (cuadrado 0.125; triángulo 0.124; hexágono 0.128; estrella 0.161). En cuadrado, triángulo, hexágono, octágono y estrella la mediana es **1 solo trazo por dibujo**. | La mano casi se detiene en cada esquina, pero **no levanta el lápiz**: la mayoría hace la figura de un tirón. |
| R10 orden y dirección | **Círculos: el 84 % va contra el reloj** (16 % a favor) y **el 76 % empieza arriba** (44 % arriba al centro, 32 % arriba a la derecha). Las caras y caritas, igual (83 % y 85 % contra el reloj). **Líneas: el 59 % va de izquierda a derecha** y el 17 % de arriba abajo; casi nadie las hace de derecha a izquierda (5 %). **Cuadrados: el 85 % empieza arriba a la izquierda y el 61 % baja primero**, o sea, también contra el reloj. Triángulos: 44 % a favor del reloj. | Son reglas claras y medidas, útiles para el "planeador" del nivel 2. (Cuidado: la mayoría de la gente es diestra, y el sentido del círculo puede cambiar con la cultura y la escritura. Quick, Draw! mezcla países; está en `dibujo_pais` por si se quiere separar.) |
| R11 repasar | Dibujos con al menos un trazo que repasa a otro: 0.7 % (cara 2.5 %, ojo 2.0 %, taza 1.8 %). | Repasar es raro en garabatos rápidos. En dibujo artístico seguramente es más común [SIN VERIFICAR]. |
| R13 pausas entre trazos | Mediana **468 ms**; la mitad está entre 307 y 749 ms; el 5 % dura menos de 152 ms y el 5 % más de 1.7 s. | Una persona tarda medio segundo entre un trazo y otro, con mucha variación. |
| Otros | Duración de un trazo: mediana 0.75 s. Trazos por dibujo: 1 en las figuras; 4 en ojo y carita; 5 en cara y hoja. | |

Las medidas por categoría (con los percentiles 5, 25, 50, 75 y 95) están en `medidas_humanas.json`. Las mismas funciones (`trazo_medidas.medir_conjunto`) sirven para medir los trazos de la máquina en T03.

**Límites de las medidas (para no engañarnos):**
- El ganchito, las esquinas y la ley de potencia dependen de umbrales que elegí yo [DECISIÓN DE DISEÑO]: ventanas de 8 % del largo y de ±0.03 unidades, y un giro de 45° para contar una esquina. Están en el código.
- El temblor (R5) se mide contra un suavizado de 50 ms y con remuestreo a 60 Hz. Con estos datos no hay que tomarlo como prueba de que el temblor no existe; es prueba de que **en Quick, Draw! no se ve**.
- La isocronía (R3) se mide en unidades normalizadas (el dibujo mide 1), no en centímetros reales.

## El vigilante de la gráfica (`herramientas/trazo_vigilante.py`)

Corre el entrenamiento y cada 5 s le pregunta a `nvidia-smi` cómo está la tarjeta. Cada 30 s lo anota en un CSV. Lo detiene si pasa de 84 °C, si `nvidia-smi` falla o si se pasa de 25 minutos. Antes de empezar revisa que la GPU esté libre. Además tiene un **modo enfriar**: arriba de 80 °C le pide al entrenamiento que haga pausas hasta bajar a 75 °C.

Pruebas que se hicieron:

| Prueba | Estado | Detalle (CSV) |
|---|---|---|
| PyTorch ve la tarjeta | **APROBADA** | `Quadro GP100`, capacidad (6, 0), torch 2.14.1+cu126. Una multiplicación de matrices de 512×512 en la GPU da lo mismo que en la CPU (error máximo 4.2e-05). |
| Entrenamiento de juguete de 1 min | **APROBADA** | `prueba_gpu_vigilante.csv`. Red de 0.33 M parámetros, 29 000 pasos. **La tarjeta subió de 44 °C a 76 °C en 61 s, con 194–200 W y un uso del 88–90 %.** |
| Corte por temperatura (límite de prueba 70 °C) | **APROBADA** en el 2.º intento | `prueba_gpu_vigilante_corte.csv`. 1.er intento (límite 60 °C): el corte llegó mientras el entrenamiento apenas cargaba PyTorch. El proceso sí murió, pero el controlador de la tarjeta lo dejó "medio vivo" y el vigilante se cayó esperándolo. Lo arreglé: ahora revisa si el proceso de verdad sigue vivo y nunca se cae. 2.º intento: a los 46 s, a 71 °C, el entrenamiento **guardó su punto de control** y paró. |
| Continuar desde el punto de control | **APROBADA** | Se retomó en los pasos 29 102, 46 124, 49 090 y 73 395 (`prueba_gpu.pt`). |
| Corte por tiempo (límite de prueba 15 s) | **APROBADA** | `prueba_gpu_vigilante_tiempo.csv`. Se detuvo a los 16 s y guardó su punto de control. |
| Modo enfriar (límites de prueba: pausa a 70 °C, sigue a 66 °C) | **APROBADA** | `prueba_gpu_vigilante_enfriar.csv`. 6 pausas de 6 a 12 s; la temperatura máxima fue 71 °C en 137 s. |
| Corte si `nvidia-smi` falla | **NO EJECUTADA** | No supe cómo simular la falla sin tocar el sistema. Usa el mismo camino para parar que el corte por temperatura, que sí se probó. |

**Para los entrenamientos de T04 en adelante (importante):**
- Hay que llamar `trazo_vigilante.esperar_si_caliente()` en cada paso del entrenamiento (es barato: solo revisa si existe un archivo), y manejar `signal.SIGBREAK` para guardar el punto de control al recibir la orden de parar. Así lo hace `prueba_gpu.py`.
- Con los valores de siempre (pausa a 80 °C, sigue a 75 °C), un entrenamiento largo no debería llegar a 84 °C. **Pero no se ha probado un entrenamiento de 25 minutos.** El primero (T04) hay que mirarlo en su CSV.
- **Hallazgo:** queda un "cascarón" del proceso que se cortó durante la carga (PID 4728, unos 300 MiB de la tarjeta). Ya no corre (su código de salida es Ctrl+C), pero el controlador no lo suelta. No consume nada. El vigilante ahora lo reconoce y lo ignora, y se debería quitar al reiniciar la PC.
