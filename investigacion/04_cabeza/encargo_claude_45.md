# Encargo 45 (Claude Opus 5.5, xhigh): arreglar los objetos que fallan en el catálogo

## Contexto

El catálogo nuevo (`proyectos/02_trazo_natural/catalogo_casa/`) ya tiene 61 objetos. Al girarlos se vio que varios se hicieron para una sola cámara, y otros tienen fallas anotadas en las revisiones. El usuario quiere **un buen catálogo** antes de pasar a los animales (H-022). Antes de enseñárselo como terminado, hay que arreglar lo que ya sabemos que está mal.

Lee `AGENTS.md`, `docs/COMO_DIBUJAMOS.md` (reglas 1 a 24, sobre todo 9, 11, 20, 21, 22 y 24), `catalogo_casa/RESULTADO.md`, `PRUEBA_VUELTA.md` y `REVISION_DIRECTOR.md`, `prueba_claude_cuarto/REVISION_DIRECTOR.md` y `prueba_astra_cocina/` (`REVISION_DIRECTOR.md`, `RECETA_8.md` y `tinta.py`): ese es el nivel que se busca. No leas los `.log` ni las carpetas `repeticion_*` y `proceso/`.

## Qué entregar, en este orden

1. **Mochila**: los pliegues de arriba hacen una carita (dos cejas y una boca); de lado, el asa flota; el cuaderno de canto parece tabla; los tirantes ganan y pierden líneas al girar. Que se vea de tela, con peso.
2. **Cama individual**: la cobija llega al piso doblada en ángulo recto, como papel. La tela pesada se amontona y hace curvas.
3. **Juguetes**: el trompo casi no se reconoce; el balón y la camioneta se ven simples junto a los objetos de Astra. Piezas reales, material y uso.
4. **Los de una sola cámara** (de Astra): cómoda (tapa de atrás del espejo), lavabo (espejo con respaldo, sobre un tramo de muro o separado en su propio objeto), regadera (por atrás se ve azulejo por fuera), tendedero (pliegues de la sábana por atrás), taza con plato (pedacito de línea suelto a 270° y 38°) y manguera (chapetón sobre un tramo de muro; el quiebre en pico).
5. **Playera del burro** (`prueba_astra_cocina/plancha.py`): el cuello es un óvalo en medio de la tela y las mangas parecen de papel.
6. **Regla 24 en los muebles que más brincan**: alacena, librero, ropero y lavabo. Mide el parpadeo antes y después con el mismo método de `PRUEBA_VUELTA.md`.

## A qué ponerle cuidado

- **No se rediseña lo que ya gusta.** Solo se toca la falla; lo demás debe verse igual. Enséñalo con un antes y después por objeto.
- Cada arreglo se mira en las 16 vistas, no solo de frente.
- La tela es lo más difícil: cada doblez es una sola línea calculada (regla 20), nace de una causa y no se corta en guiones.
- Si un arreglo no queda mejor que el original, dilo y deja el original.

## Cómo trabajar y límites

- Escribe **solo** en `proyectos/02_trazo_natural/prueba_claude_correcciones/` (ya existe). Los cuartos, el catálogo y el código de Astra solo se leen: copia a tu carpeta lo que vayas a cambiar y di de dónde salió.
- Un módulo por objeto, con una función que devuelva el modelo igual que el original, para que `catalogo_casa/objetos.json` lo cargue cambiando solo carpeta y módulo. Deja esas entradas listas en `entradas_catalogo.json`; el cambio en el catálogo lo hace el director.
- Para ver las 16 vistas puedes usar `catalogo_casa/generar.py` como módulo o copiar su parte, siempre escribiendo en tu carpeta.
- **Solo procesador**: `CUDA_VISIBLE_DEVICES=-1`, sin Ollama, no más de 2 de los 4 núcleos.
- No instales paquetes, no hagas commits, no subas nada. Sin marcas ni personajes ni generadores de imágenes.
- Lleva `AVANCE.md` de pocas líneas, al día al cerrar cada objeto: la cuota se puede cortar y te reanudan ahí.
- Tope: 3 horas de trabajo. Si recortas, recorta el punto 6 y dilo.

## Cierre, en español sencillo

- Una carpeta por objeto con `hoja_vistas.png`, `vuelta.mp4` y `antes_despues.png` (los mismos tres ángulos).
- `lamina_antes_despues.png` con todos, `generar.py` con su comando y `--repetir`, y `RESULTADO.md` de una página: qué se arregló, qué no, el parpadeo antes y después, y las comprobaciones (APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA). Si convence o no, lo decide el usuario.
