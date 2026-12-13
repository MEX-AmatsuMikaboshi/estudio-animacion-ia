# Mapa del proyecto

Sirve para ir de una pregunta al archivo que la responde. Se abre la fila que hace falta, no todas.

## Documentos

| Tema | Ruta | Cuándo consultar |
|---|---|---|
| Reglas para los agentes | `AGENTS.md` (Codex) y `CLAUDE.md` (Claude, que importa `AGENTS.md`) | Siempre: se cargan solos. |
| Meta y límites del estudio | `VISION_DEL_ESTUDIO.md` | Al definir algo nuevo o si hay duda de alcance. |
| Plan: qué sigue y qué está en pausa | `ENFOQUE.md` | Al empezar y al elegir trabajo. |
| **Cómo dibujamos** (regla vigente) | `docs/COMO_DIBUJAMOS.md` | Antes de dibujar o rehacer cualquier objeto. |
| Tarea abierta | `RUN_ACTIVE.md` | Solo existe mientras hay una tarea abierta de `ENFOQUE.md`. |
| Decisiones del usuario | `HUMAN_DECISIONS.md` | Cuando la tarea toque una decisión suya o haga falta una autorización. |
| Cómo usar las herramientas | `README.md` | Para correr, regenerar o respaldar. |
| El método de trabajo | `docs/METODOLOGIA.md` | Por sección, cuando surja una situación (capítulo 14: qué actualizar). |
| Decisiones técnicas | `docs/adr/` | Antes de cambiar lo que regula cada una. ADR-001: Git local. ADR-002: copia en GitHub. ADR-003: pluma sobre modelo detallado. |
| Bitácora histórica | `PROGRESO.md` | Para buscar qué pasó en una fecha. No se lee de entrada. |

## Áreas de trabajo

| Área | Dónde empezar | Comprobación | Reglas o decisión |
|---|---|---|---|
| **Catálogo nuevo de la casa** (61 objetos con la regla vigente) | `proyectos/02_trazo_natural/catalogo_casa/CASA.md`, `lamina_general.png` y `generar.py` | `RESULTADO.md`, `PRUEBA_VUELTA.md` y `REVISION_DIRECTOR.md` | H-021, H-022 |
| Catálogo anterior (68 entradas) | `proyectos/02_trazo_natural/catalogo_objetos/INDICE.md` y `generar.py` | `verificar_catalogo.py` (resultado en `verificacion.json`) | `FORMATO.md`; H-006, H-008 |
| Objetos aprendidos de referencias | `catalogo_objetos/referencias_estudiadas.py` | `lamina_referencias.png`, `lamina_puntas_asa.png` | H-009 |
| Reconstrucción 3D de dibujos de referencia | `herramientas/reconstruir_silla.py` y `herramientas/reconstruir_taza.py` | `proyectos/02_trazo_natural/estudio_referencias/reconstruccion_v1/README.md` | H-009 |
| Director: de un pedido a trazos | `herramientas/trazo_director_v6.py` | — | `proyectos/02_trazo_natural/director/GUION.md` |
| Mano de producción | `proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/mano_v15_c3.pt` | Examen de nivel 2 (en pausa, T11) | H-004 |
| Bucle de Codex (en pausa) | `proyectos/02_trazo_natural/bucle/bucle.ps1` | Estado y siguiente acción en `bucle/ESTADO_ACTUAL.md` | Cola propia en `bucle/TAREAS.md`, debajo de `ENFOQUE.md`; H-005 |
| Referencias de anime legales | `investigacion/17_referencias_anime/` | Inventarios `indice_por_areas.csv` y `fuentes_libres.csv` | `derechos_y_metodo.md`, `licencias.md`; H-009 |
| Biblioteca de conocimiento | `conocimiento/README.md` y `conocimiento/99_hoja_de_ruta.md` | `python -I herramientas/construir_grafo.py` | Regla de fuentes en `AGENTS.md` |
| Encargos a Codex | `investigacion/04_cabeza/encargo_codex_NN.md` | Proceso estándar de video en `encargo_codex_02.md` | H-013 |
| Cuota de Codex | `herramientas/medir_cuota_codex.py` | — | H-005 |
| Visión local | Ollama `gemma4:12b` o la app `C:\Users\USUARIO\Documents\Codex\2026-10-31\o\outputs\VisionLocal` | — | H-013 |
| Respaldo en el disco D: | `herramientas/respaldar.ps1` | `herramientas/respaldo_local.log` | — |
| Guadalupe (en pausa) | `proyectos/01_guadalupe/` | — | `ENFOQUE.md`, paso 4 |

Rutas comprobadas el 2026-12-08. Si una no existe, se busca la real y se corrige solo esa fila.
