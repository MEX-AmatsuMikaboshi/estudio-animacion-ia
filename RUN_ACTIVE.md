# RUN_ACTIVE

- Entrega: E-03, muebles y cuartos de la casa con la nueva regla (`docs/COMO_DIBUJAMOS.md`, H-021).
- Estado: EN_CURSO (2026-12-12). El usuario pidió lanzar a Astra y a Claude a la vez y que rinda lo más posible.
- Claude dirige desde el chat. Cada agente escribe solo en su carpeta, para comparar sin mezclar.

| Encargo | Quién | Qué | Carpeta en `proyectos/02_trazo_natural/` | Estado |
|---|---|---|---|---|
| 34 | Claude Opus 5.5, xhigh | Sofá, mesa de centro, comedor, estufa | `prueba_claude_objetos/` | Terminado y revisado (`REVISION_DIRECTOR.md`) |
| 35 | Claude Opus 5.5, xhigh | La sala | `prueba_claude_sala/` | Terminado y revisado (`REVISION_DIRECTOR.md`) |
| 33 | Astra 6.3, xhigh | Corregir la recámara, ropero y cómoda con espejo | `prueba_astra_recamara/` | Lanzado el 12 a la 1:40 |
| 37 | Astra 6.3, xhigh | El baño | `prueba_astra_bano/` | Arranca solo si el 33 termina bien |
| 36 | Claude Opus 5.5, xhigh | Corregir la sala y hacer la cocina | `prueba_claude_casa/` | Lanzado el 12 a la 1:40 |

- Lanzador: `bash herramientas/turno_agente.sh astra|claude ENCARGO CARPETA`. Si se acaba la cuota, espera y reanuda la misma sesión. Registros: `astraN.log` y `claudeN.log` en cada carpeta; avance en `AVANCE.md`.
- Corren en segundo plano desde el chat: si se cierra la app o se apaga la PC, se cortan. Para retomar a mano: `codex exec resume ID` o `claude -p --resume ID`; el ID está al principio de cada registro.
- NEXT_ACTION: al terminar cada uno, (1) mirar las imágenes completas y con acercamientos, (2) repetir `generar.py` y comparar, (3) comprobar que nada cambió fuera de sus carpetas, (4) escribir `REVISION_DIRECTOR.md`. Con los tres listos: comparar para el usuario, correr `herramientas/exportar_github.py`, actualizar el `README.md` de la copia con la nueva regla, revisar datos personales e imágenes ajenas, y subir a GitHub (H-021).
- Pendiente del usuario: decir si los objetos y la sala de Claude le convencen.
