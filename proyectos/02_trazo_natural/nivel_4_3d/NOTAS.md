# Nivel 4 · El "cerebro de la forma" (T14)

Claude, 2026-11-28 16:05–16:15. Todo en el procesador (sin gráfica). Nada de esto está aprobado: es propuesta.

## Qué es, en sencillo

Hasta ahora la mano copiaba una forma que ya estaba dibujada. Desde aquí, la IA **sabe qué está dibujando**: una caja, una pelota, un cilindro, un cono o una pirámide **en 3D**, con su tamaño y hacia dónde está girada, vista por una cámara con perspectiva. Con eso **calcula** dónde cae cada línea en el papel. Si se le pide otra vista, gira la figura y vuelve a calcular: no necesita haberla dibujado antes.

Son tres piezas, como dice el plan del usuario:

1. **El cerebro de la forma** (`herramientas/trazo_espacio3d.py`: `Figura`, `Camara`, `lineas_de`). Calcula tres tipos de línea. Todo esto es **[CÁLCULO]**, geometría de la cámara de agujerito, no una fuente:
   - **contorno**: las aristas que se ven y la silueta (el borde de la pelota, los lados del cilindro y del cono);
   - **ocultas**: lo que queda detrás;
   - **construcción**: las aristas de la caja y de la base de la pirámide alargadas (el "andamio", incluidas las de atrás, como se hace en Drawabox), la cruz al centro de cada cara visible de la caja, el ecuador y el meridiano de la pelota (la cruz del atari), las elipses completas de las tapas, los ejes y las diagonales de la base de la pirámide.
2. **El planeador** (`Planeador`): ordena esas líneas como un diseñador, con lo **[MEDIDO]** en OpenSketch (T13, `investigacion/14_trazo_natural/perspectiva/habitos_opensketch.md`):
   - primero la construcción, suave, y después el contorno, firme. Presión media: 0,24 contra 0,37; se usa para el grosor y el tono;
   - la construcción se pasa de la esquina: mediana +5,5 % del largo, y 1 de cada 3 se queda corta. El contorno casi no: +1,1 %;
   - las elipses de construcción se dan en más de una vuelta (mediana 1,85, con un tope de 3) y cada vuelta cambia apenas de tamaño (±2 %, [DECISIÓN DE DISEÑO]);
   - el contorno va en tramos cortos (9 % del lienzo). Se supone que la figura ocupa el 60 % del lienzo: eso es una [DECISIÓN DE DISEÑO, SIN MEDIR];
   - velocidad: construcción 819 px/s y contorno 290 px/s en un lienzo de 691 px. La mano pone la forma del ritmo y el planeador, qué tan rápido;
   - de Quick, Draw! **[MEDIDO]** (`nivel_2_figuras/plan_humano.json`): las elipses van contra el reloj el 84 % de las veces y empiezan arriba. Las pausas entre trazos son las de `circle`;
   - dentro de cada grupo, empieza por la línea más grande y luego va a la más cercana a donde quedó el lápiz, con algo de azar (idea del puente, T09).
3. **La mano** (`Dibujante`): la mano v12 (pesos `nivel_3_rasgos/mano_v8_c3.pt`, CPU) dibuja cada trazo. Usa la escala del puente (0,46 × el lado de la figura) y la revisión de 4 px: si se sale, repite con otra semilla, y si sigue mal, hace el trazo "de un toque".

`pintar()` dibuja el resultado: entra y sale fino, y el grosor y el tono siguen la presión. Es [DECISIÓN DE DISEÑO].

## Comandos (desde la raíz del estudio)

```
python -I herramientas/trazo_espacio3d.py prueba proyectos/02_trazo_natural/nivel_4_3d/prueba_puntos_de_fuga.json
python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/hoja_figuras_3d.py
```

El primero tarda menos de 1 s y el segundo unos 15 s; ninguno usa la gráfica. Para usarlo desde otro script:

```python
import trazo_espacio3d as e3
cam = e3.Camara(distancia=5, altura=1.7)            # altura de la cámara = línea del horizonte
fig = e3.Figura("cilindro", tam=(0.9, 1.3, 0.9), giro=(30, 0, 0))   # yaw, pitch, roll en grados
lineas = e3.lineas_de(fig, cam)
esc, desp = e3.ajustar(lineas, 300)                  # cabe en una celda de 300 px (no cambia la perspectiva)
plan = e3.Planeador(semilla=0).planear(lineas, "cilindro")
dibujo = e3.Dibujante(semilla=0).dibujar(plan, lado_px)   # lado_px = lado del contorno en el papel
```

## Pruebas

| Prueba | Estado | Números |
|---|---|---|
| Puntos de fuga de la caja: girando de 0 a 360° cada 15°, 3 tamaños, 3 alturas de cámara, con y sin inclinación, más 4 giros con pitch y roll (436 casos) | **APROBADA** | Peor distancia de una arista al punto de fuga calculado: 5,6 × 10⁻¹² px (meta < 1 px). Cuando no hay punto de fuga (aristas paralelas al papel), quedan paralelas con 0,0° de diferencia. Aristas visibles: 4, 7 o 9, las únicas posibles en una caja. Archivo: `prueba_puntos_de_fuga.json` |
| Las 5 figuras en 3 ángulos con la mano (`hoja_figuras_3d.png`) | **HECHA** (no es examen) | Todos los trazos los hizo la mano: 0 de un toque y 1 trazo repetido en total (en el cono desde abajo). Desvío de la mano a la guía: medio 0,25–0,31 px (0,11–0,14 % del lado) y máximo 0,95–3,14 px. Archivo: `hoja_figuras_3d.json` |

Ojo: la prueba de fuga comprueba que **el cálculo** está bien, no que la mano dibuje bien la perspectiva. Eso se examina en T15, con los puntos de fuga sacados de las aristas que dibuje la mano.

En el camino encontré y arreglé dos errores míos:
- La prueba agrupaba las aristas paralelas con el valor absoluto de su dirección, y a 45° juntaba dos familias distintas.
- La variación entre vueltas de las elipses salía unas 10 veces más grande de lo querido (±22 % en vez de ±2 %) y temblorosa: las vueltas de la pelota se salían. Ahora es suave, con un valor cada media vuelta.

## Lo que se ve (lo miré)

- `hoja_figuras_3d_mano.png` (sin guía) parece un boceto de construcción: líneas azul grisáceo suaves que cruzan las esquinas, y encima el contorno negro en tramos.
- `tira_caja.png`: primero todo el andamio (también las aristas de atrás), luego las cruces de las caras y al final el contorno.

## Lo que falta o está flojo (para T15 en adelante)

- **Tarda mucho**: la caja, 44 s. Las pausas entre trazos vienen de Quick, Draw! (mediana 0,66 s). OpenSketch no las midió todavía y un diseñador seguramente va más rápido. Hay que medirlas en OpenSketch.
- **"Serrucho"** en las líneas finas de construcción: el temblor de la mano (de ratón, Quick, Draw!) se ve como escalones de 1 px. En T15 se compara con los trazos de diseñadores. Si no se parecen, toca la "mano de diseñador" (continuar la v8 con OpenSketch, en la GPU con el vigilante).
- La silueta de la pelota y las elipses de contorno salen muy redondas: la mano casi no se aparta (0,3 px en promedio). Puede verse "de computadora"; el examen de T15 lo dirá.
- Una sola figura por dibujo: todavía no calcula qué tapa una figura a otra. Hace falta para T18 (taza, casita).
- No hay línea del horizonte ni sombra.
