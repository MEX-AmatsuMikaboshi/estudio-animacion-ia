# Encargo 43: el catálogo nuevo de la casa

Claude Opus 5.5 por CLI, 2026-12-12, solo con el procesador. Nada se rediseñó: se ordenó lo que ya existía. **Todo espera el visto bueno del usuario.**

**Abrir primero: [`lamina_general.png`](lamina_general.png)**. Luego el índice de un cuarto, por ejemplo el de la [bodega](bodega/INDICE.md), y la [hoja de la bicicleta](bodega/bicicleta/hoja_vistas.png).

## Cuántos objetos quedaron

**45 objetos**, 27 de Astra y 18 de Claude, cada uno en su carpeta con hoja de 16 vistas (8 giros × 2 alturas, misma escala), vuelta de 72 cuadros a 720 px y ficha de media página.

| Cuarto | Objetos | | Cuarto | Objetos |
|---|---|---|---|---|
| Cuarto de la mamá | 4 (Astra) | | Cocina | 7 (2 de Astra, 5 de Claude) |
| Cuarto del hijo | 8 (Claude) | | Baño | 4 (Astra) |
| Sala | 4 (Claude) | | Lavandería | 6 (Astra) |
| Comedor | 7 (6 de Astra, 1 de Claude) | | Bodega | 5 (Astra) |

Decisiones al juntar [DECISIÓN DE DISEÑO]:
- La sala de Claude sale del encargo 36 (`prueba_claude_casa`), aunque no estaba en la lista: ahí está su última versión.
- La cama y el buró de Astra salen de la recámara (encargo 33), que corrigió las del 32.
- La silla del encargo 32 de Astra quedó en la **cocina**, porque Claude la usa ahí. La silla nueva de tres barrotes va en el comedor.
- Las dos mesas de comedor (de Astra y de Claude) van juntas, cada una con su autor.
- El patio (encargo 42) no se tocó. Para agregarlo se copia una entrada de `objetos.json` y se corre `generar.py` con su nombre.

## Objetos que se ven rotos desde algún ángulo

No se arregló ninguno; están anotados en su ficha y en los pendientes del `INDICE.md` de su cuarto:

1. **Lavabo**: el espejo flota en el aire, porque su pared no es parte del objeto, y por detrás muestra los reflejos del vidrio.
2. **Regadera**: por detrás solo hay dos muros con azulejo por fuera; está hecha para verse desde adentro.
3. **Cómoda**: por detrás, el espejo es un aro vacío, sin tapa.
4. **Tendedero**: por detrás, la sábana es una hoja lisa, sin su doblez ni sus pliegues.
5. **Mochila**: de lado, el asa parece flotar aparte del cuerpo.
6. **Taza con plato**: a 270° y 38° queda un pedacito de línea suelto junto a la cuchara.

Hay detalles más leves, que solo van en la ficha:
- piezas de pared que aquí cuelgan sin muro: toallero, escoba, las llaves de la lavadora y del lavadero;
- la alacena, que se ve por arriba cuando en la cocina se ve por abajo;
- el trompo, que en el modelo está parado y en el cuarto acostado;
- la camioneta, que tiene el frente hacia un costado.

## Qué falta en la casa

Está en [`CASA.md`](CASA.md), cuarto por cuarto. En corto:
- el patio entero, que es el encargo 42;
- sartén, cuchillo, tabla de picar, licuadora y microondas en la cocina;
- plancha y burro, y trapeador en la lavandería;
- peluche en el cuarto del hijo, y librero y lámpara de pie en la sala.

Muchas cosas ya existen dentro de las escenas sin hoja propia y serían fáciles de pasar al catálogo. Por ejemplo, la manguera y la maceta de la bodega servirían para el patio.

## La prueba de la línea al girar

Está en [`PRUEBA_VUELTA.md`](PRUEBA_VUELTA.md). La línea **no tiembla**: vetas y pliegues se quedan en su lugar de un cuadro al siguiente. Los saltos se juntan cuando el objeto queda de canto (en 37 de los 45):
- lo plano se vuelve raya en un solo cuadro;
- las bisagras y jaladeras se apagan todas juntas;
- la orilla de las repisas se parte en pedacitos.

La tela (mochila, mantel, toalla) sí gana y pierde líneas lejos de esos giros. Peores casos: tendedero, alacena, librero, ropero y lavabo.

## Comprobaciones

| Qué | Resultado | Cómo |
|---|---|---|
| `generar.py` dibuja por nombre sin copiar ni cambiar el código original | APROBADA | Probado primero con cubeta, sofá y la mesa de Claude (otro motor); cada objeto en su propio proceso |
| Los 45 objetos con hoja, vuelta, miniatura y ficha | APROBADA | Lote de 965 s, sin fallas. Los 45 videos se abren con 72 cuadros de 720 px |
| Nada recortado | APROBADA | Margen mínimo de 24 px en las hojas y 27 px en las vueltas (`datos.json`) |
| Misma escala en las 16 vistas | APROBADA | Una sola distancia y un solo foco por objeto, calculados para que quepan los 16 giros |
| Medidas sacadas del modelo | APROBADA | Caja que encierra el modelo, en `datos.json` y en cada ficha |
| Fichas escritas mirando cada hoja | APROBADA | 45 hojas miradas, con acercamientos de las dudas en `revision/` |
| Se repite igual | APROBADA | Cubeta y sofá redibujados en `repeticion_20261212/`: hojas, miniaturas y videos idénticos byte por byte |
| Solo procesador, máximo 2 núcleos, sin Ollama | APROBADA | CUDA apagado, un hilo, procesos fijados a los procesadores lógicos 14 y 15 |
| No se escribió fuera de `catalogo_casa/` | APROBADA por fecha | 0 archivos cambiados desde las 15:45 en las 10 carpetas de origen y en el catálogo viejo, y ningún `__pycache__` nuevo. `git status`: BLOQUEADA, sin permiso |
| Arreglar la línea o los objetos rotos | NO EJECUTADA | Fuera del encargo |
| Visto bueno del usuario | NO EJECUTADA | Lo decide él |
| Commits y subidas | NO EJECUTADAS | Prohibidas en este encargo |

**Tiempo:** unos 40 minutos de reloj en dos tramos, porque la sesión se cortó de 16:10 a 19:25. No hubo que recortar videos.

**Repetir:** `python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py --todos`, luego `fichas.py` y `generar.py --indices --lamina`. Las fichas salen de `fichas_texto.md` con `fichas.py`. Para revisar de cerca: `mirar.py` (celdas de las hojas) y `cuadros.py` (cuadros de la vuelta).
