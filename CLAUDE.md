# Estudio de Animación IA

@AGENTS.md

Lo de arriba es el contrato común con Codex. Aquí va solo lo propio de Claude. El usuario habla español: hay que explicarle todo en palabras sencillas.

## Al empezar un chat nuevo

1. Lee `ENFOQUE.md`: qué se hace ahora, qué queda en pausa y qué tiene que decidir el usuario.
2. Si existe `RUN_ACTIVE.md`, reanuda desde su `NEXT_ACTION` después de contrastarlo con `git status` y los archivos.
3. Usa `INDEX.md` para ubicar el área y `HUMAN_DECISIONS.md` cuando toques una decisión del usuario.
4. `PROGRESO.md` ya no se lee de entrada: es la bitácora hasta el 2026-12-08. Se busca en ella por fecha o tema.

## Cómo se lleva la memoria (metodología, desde el 2026-12-08)

- **Plan:** `ENFOQUE.md`. Cada entrega tiene ID y estado; solo una va EN_CURSO.
- **Tarea abierta:** `RUN_ACTIVE.md` en la raíz. Se crea al abrir una entrega que tome más de una sesión; se reemplaza (no se acumula) y se marca CERRADA al terminar. El bucle de Codex lleva el suyo en `proyectos/02_trazo_natural/bucle/ESTADO_ACTUAL.md`.
- **Decisiones del usuario:** `HUMAN_DECISIONS.md`, con fecha y cita. Lo que propone Claude se marca [PROPUESTA DE CLAUDE] hasta que él lo apruebe.
- **Decisiones técnicas importantes:** un ADR en `docs/adr/`.
- **Historia:** Git local (`docs/adr/ADR-001-git-local.md`). Claude hace los commits, con rutas concretas, al cerrar un avance coherente. Nunca se sube a un remoto.
- Antes de cerrar, revisa la tabla del capítulo 14 de `docs/METODOLOGIA.md` y actualiza solo lo afectado.

## Carpetas

- `conocimiento/`: la biblioteca que consultan los agentes, con fichas en Markdown. Empezar por `README.md` y `99_hoja_de_ruta.md`. Los módulos 01 y 02 se escribieron sin fuentes y hay que revisarlos.
- `investigacion/`: material crudo de cada fase: encargos a Codex (`encargo_codex_NN.md`), videos procesados, imágenes de artículos y listas para aprobar.
- `proyectos/`: producciones reales. `01_guadalupe/` es el primer proyecto (piloto de la primera aparición, en pausa); `02_trazo_natural/` es donde se trabaja ahora.
- `herramientas/`: scripts. `construir_grafo.py` indexa la biblioteca; hay que correrlo después de cada ficha nueva (`python -I herramientas/construir_grafo.py`). `respaldar.ps1` copia el proyecto y la memoria de Claude al disco USB D: (`D:\Respaldos_Estudio_Animacion_IA\`); nunca borra nada en el respaldo.

## Codex

- **El trabajo pesado lo hace Codex**: descargas de YouTube (con yt-dlp), audio, video, transcripciones, imágenes de artículos y búsquedas largas.
  `codex exec -m gpt-6.2-sol -c model_reasoning_effort=low -c web_search=live --skip-git-repo-check -o <resumen.txt> "Lee encargo_codex_NN.md y cúmplelo"`
- Se corre en segundo plano desde `investigacion/04_cabeza/`.
- Codex corre sin pedir aprobación, así que el encargo se escribe en un archivo `.md` y debe ser acotado: dónde escribir, qué no tocar, no inventar datos y no usar PDFs piratas.
- El proceso estándar de cada video está en `encargo_codex_02.md`.
- Claude dirige y verifica: revisa a mano algunos datos contra `transcripcion.txt` antes de usarlos.

## Visión local

- **Las imágenes las mira la visión local**, no Claude: `gemma4:12b` en Ollama (Codex lo llama por la API), o la app VisionLocal en `C:\Users\USUARIO\Documents\Codex\2026-10-31\o\outputs\VisionLocal`.
- Equipo: Quadro GP100 de 16 GB; `qwen3:14b` es solo texto.
- **gemma4 se equivoca seguido** (confunde vistas, da cifras distintas en cada intento): vale más lo que Codex comprueba en los dibujos.

## Fases

Se avanza por fases: investigar, aprobar, escribir fichas y al final probar.
