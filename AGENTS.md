# Contrato de trabajo del Estudio de Animación IA

Vale para Claude y para Codex. El método completo está en `docs/METODOLOGIA.md`: se consulta por sección cuando una situación lo pide, no entero.

## Qué es

Un estudio de animación estilo anime hecho con agentes de IA **locales** que dibujan trazo por trazo, sin generadores de imágenes. La meta y sus límites están en `VISION_DEL_ESTUDIO.md`; el plan vigente, en `ENFOQUE.md`.

## Límites que siempre aplican

- Trabaja dentro del encargo. No abras frentes fuera de `ENFOQUE.md` sin que el usuario lo apruebe.
- Preserva el trabajo ajeno: no borres ni sobrescribas el catálogo, resultados, etiquetas o respaldos. Escribe salidas en carpetas nuevas.
- No publiques, no subas el repositorio a ningún remoto y no contactes a terceros.
- Material de referencia solo **legal y gratis**: nada de sitios ni PDFs piratas, no se entrena con anime ajeno y al catálogo van medidas y reglas, nunca píxeles (`investigacion/17_referencias_anime/derechos_y_metodo.md`).
- Toda regla lleva fuente verificable (libro con ISBN, profesional reconocido, video con URL y minuto). Si no, se marca [SIN VERIFICAR], [CÁLCULO] o [DECISIÓN DE DISEÑO]. No inventes datos.
- **Solo el procesador.** La PC se apaga con carga de la tarjeta gráfica: la GPU se usa solo con permiso del usuario y con el tope de 120 W puesto.
- No mandes archivos privados ni secretos a servicios externos.
- Di qué se comprobó y cómo: APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA. Código escrito no es código probado.

## Cómo orientarse

1. `ENFOQUE.md`: qué se hace ahora y qué está en pausa.
2. `RUN_ACTIVE.md`, si existe: la tarea abierta y su `NEXT_ACTION`. Contrástalo con los archivos y con `git status`.
3. `INDEX.md`: dónde está cada cosa. Antes de dibujar un objeto, `docs/COMO_DIBUJAMOS.md`.
4. `HUMAN_DECISIONS.md`: cuando la tarea toque una decisión del usuario.

`PROGRESO.md` es la bitácora histórica (hasta el 2026-12-08): se busca en ella por fecha o tema, no se lee de entrada.

## Al terminar

- Actualiza solo los documentos afectados (tabla del capítulo 14 de `docs/METODOLOGIA.md`).
- Codex no hace commits. Claude revisa y guarda en Git local con rutas concretas.
- Escribe en español sencillo: el usuario no es programador ni dibujante.
