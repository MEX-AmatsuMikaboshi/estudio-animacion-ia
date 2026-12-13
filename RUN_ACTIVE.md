# RUN_ACTIVE

- Entrega: E-03, muebles y cuartos de la casa con la nueva regla (`docs/COMO_DIBUJAMOS.md`, H-021).
- Estado: EN_CURSO (2026-12-12). El usuario pidió lanzar a Astra y a Claude a la vez y que rinda lo más posible.
- Claude dirige desde el chat. Cada agente escribe solo en su carpeta, para comparar sin mezclar.

| Encargo | Quién | Qué | Carpeta en `proyectos/02_trazo_natural/` | Estado |
|---|---|---|---|---|
| 33 | Astra 6.3 | Recámara corregida, ropero y cómoda | `prueba_astra_recamara/` | Terminado y revisado. Lo mejor hasta ahora |
| 34 | Claude Opus 5.5 | Sofá, mesas, estufa | `prueba_claude_objetos/` | Terminado y revisado |
| 35 | Claude Opus 5.5 | La sala | `prueba_claude_sala/` | Terminado y revisado |
| 36 | Claude Opus 5.5 | Sala corregida y cocina | `prueba_claude_casa/` | Terminado y revisado; falla el mantel |
| 37 | Astra 6.3 | El baño | `prueba_astra_bano/` | Terminado a las 4:08 y revisado. Al nivel de la recámara |
| 38 | Claude Opus 5.5 | Corregir la cocina y cuarto del hijo | `prueba_claude_cuarto/` | Terminado a las 15:37 y revisado. Lo mejor de Claude; fallan la cobija en el piso y las líneas cortadas de las cortinas |
| 39 | Astra 6.3 | La lavandería | `prueba_astra_lavanderia/` | Terminado a las 9:08 y revisado. El tendedero, lo mejor |
| 40 | Astra 6.3 | La bodega | `prueba_astra_bodega/` | Terminado a las 9:51 y revisado. El mejor cuarto; la bicicleta, el mejor objeto |
| 41 | Astra 6.3 | El comedor | `prueba_astra_comedor/` | Terminado a las 14:25 y revisado. Resolvió el mantel; fallan las cortinas |
| 42 | Astra 6.3 | La entrada y el patio (último cuarto) | `prueba_astra_patio/` | Terminado a las 19:10 y revisado. Muy buenos objetos; el patio se siente vacío y la enredadera falla |
| 43 | Claude Opus 5.5 | Catálogo nuevo de la casa: ficha, vistas y vuelta por objeto, y `CASA.md` | `catalogo_casa/` | Terminado a las 19:32 y revisado. 45 objetos, más 10 del patio agregados desde el chat: 55 |
| 44 | Astra 6.3 | Cosas chicas de la cocina (licuadora, tabla, sartén, olla, microondas) y plancha con burro | `prueba_astra_cocina/` | Terminado a las 19:59 y revisado. Lo mejor hasta ahora; falla la playera del burro. Ya está en el catálogo |
| 45 | Claude Opus 5.5 | Arreglar doce objetos del catálogo | `prueba_claude_correcciones/` | Terminado a las 20:59 y revisado. Once ya están en el catálogo; el balón se queda con la versión anterior |

- Las revisiones están en `REVISION_DIRECTOR.md` de cada carpeta.
- GitHub: actualizado el 12 en la noche con los encargos 31 a 45, las cortinas y el catálogo nuevo.
- Lanzador: `bash herramientas/turno_agente.sh astra|claude ENCARGO CARPETA`. Si se acaba la cuota, espera y reanuda la misma sesión. Registros: `astraN.log` y `claudeN.log`; avance en `AVANCE.md`.
- Corren en segundo plano desde el chat: si se cierra la app o se apaga la PC, se cortan. Para retomar a mano: `codex exec resume ID` o `claude -p --resume ID`; el ID está al principio de cada registro.
- NEXT_ACTION: no hay ningún agente corriendo. Esperar la opinión del usuario sobre el catálogo y las cortinas. Sigue dentro de E-03, si él dice que sí: lo que falta en `CASA.md` y pasar a los cuartos las versiones corregidas. Antes de animar: el brinco del contorno al quedar de canto. Codex quedó en 78 % de la semana (se renueva el 18 a las 22:41); no lanzar más antes del lunes para dejarle cuota al usuario.
- Pendiente del usuario: su opinión de la recámara nueva, la sala, la cocina, el baño, la lavandería y la bodega; elegir las cortinas del comedor, A rectas o B amarradas (`prueba_comedor_cortinas/lamina_cortinas.png`).
- Catálogo nuevo: 61 objetos con ficha, 16 vistas y video (H-022). Todos esperan el visto bueno del usuario.
