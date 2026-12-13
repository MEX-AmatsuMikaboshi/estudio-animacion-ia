# Encargo 43 (Claude Opus 5.5, xhigh): el catálogo nuevo de la casa, con ficha por objeto

## Contexto

El usuario preguntó si cada objeto tiene su propia ficha (H-022 en `HUMAN_DECISIONS.md`). Los 68 del catálogo anterior sí; los dibujados con la regla nueva (`docs/COMO_DIBUJAMOS.md`) solo tienen modelo y tres vistas. Quiere juntar un buen catálogo antes de pasar a los animales. Esto es poner en orden lo que ya existe: **no se rediseña ningún objeto**.

Lee `AGENTS.md`, `docs/COMO_DIBUJAMOS.md`, el paso 2 de `ENFOQUE.md`, `catalogo_objetos/FORMATO.md`, una ficha vieja (`catalogo_objetos/silla_barrotes/ficha.md`) y, de cada cuarto, `RESULTADO.md` y `REVISION_DIRECTOR.md`. No leas los `.log`, ni las carpetas `repeticion_*` y `proceso/`.

## De dónde salen los objetos (en `proyectos/02_trazo_natural/`)

- Astra: `prueba_astra_objetos`, `prueba_astra_recamara`, `prueba_astra_bano`, `prueba_astra_lavanderia`, `prueba_astra_bodega`, `prueba_astra_comedor`.
- Claude: `prueba_claude_objetos`, `prueba_claude_sala`, `prueba_claude_cuarto`.
- `prueba_astra_patio` todavía se está haciendo: **no la toques**. El catálogo debe dejar fácil agregar sus piezas después.
- Si un objeto tiene varias versiones del mismo autor, va la última. Si Astra y Claude hicieron el mismo mueble, van los dos, cada uno con su autor.

## Qué entregar, en este orden

1. **`generar.py`**: un solo comando que dibuja cualquier objeto por su nombre, usando el código original de cada carpeta **sin copiarlo ni cambiarlo**. Los módulos se llaman igual entre carpetas (`mesa`, `silla`, `tinta`): carga cada objeto en su propio proceso. Pruébalo con tres objetos distintos antes de seguir.
2. **Una carpeta por objeto** con:
   - `hoja_vistas.png`: 8 giros por 2 alturas, misma escala, con fondo blanco y sin recortar nada;
   - `vuelta.mp4`: una vuelta completa a tamaño chico (unos 720 px, 72 cuadros);
   - `ficha.md`, media página: qué es y en qué cuarto vive, autor y encargo, cómo está armado, medidas (sácalas del modelo, no las inventes), qué lo hace reconocible, huella de uso y su causa, qué le falta según la revisión, fuentes que ya citaba su cuarto, comando para repetirlo y estado **"espera el visto bueno del usuario"**.
3. **`INDICE.md`** por cuarto, con una imagen chica o enlace por objeto, y `lamina_general.png` con todos los objetos a la vista.
4. **`CASA.md`**: inventario por cuarto. Qué ya tenemos con la regla nueva, qué está solo en el catálogo viejo y qué falta. Parte de la tabla del paso 2 de `ENFOQUE.md`.
5. **La prueba pendiente de la línea:** con las vueltas, revisa si la línea brinca, parpadea o se corta al girar. Elige cinco objetos muy distintos, mira cuadros seguidos y mide algo simple (por ejemplo, cuánta tinta cambia entre cuadros). Escríbelo en `PRUEBA_VUELTA.md` con los peores casos. Solo se mide y se cuenta; no se arregla aquí.

## Cómo trabajar y límites

- Escribe **solo** en `proyectos/02_trazo_natural/catalogo_casa/` (ya existe). El catálogo viejo y los cuartos solo se leen.
- **Solo procesador**: `CUDA_VISIBLE_DEVICES=-1`, sin Ollama, no más de 2 de los 4 núcleos: Astra trabaja al mismo tiempo.
- Todo lo repetitivo, con un programa. Las fichas se escriben mirando el objeto: nada de texto de relleno igual en todas.
- Mira cada hoja de vistas. Si en algún ángulo el objeto se ve roto (caras que faltan, piezas en el aire), **no lo arregles**: anótalo en su ficha y en la lista de pendientes del `INDICE.md`. Varios objetos se diseñaron para verse de frente.
- No instales paquetes, no hagas commits, no subas nada. Sin generadores de imágenes.
- Lleva `AVANCE.md` de pocas líneas, al día: la cuota se puede cortar y te reanudan ahí.
- Tope: 3 horas de trabajo. Si recortas, recorta los videos y dilo.

## Cierre, en español sencillo

`RESULTADO.md`, una página: cuántos objetos quedaron, qué objetos se ven rotos desde algún ángulo, qué falta en la casa y las comprobaciones (APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA). Abrir primero: `lamina_general.png`.
