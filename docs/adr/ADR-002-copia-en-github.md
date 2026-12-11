# ADR-002 — Copia aparte para GitHub

- Estado: ACEPTADA. Decisión técnica de Claude dentro de H-018.
- Fecha: 2026-12-11.

## Decisión

El repositorio local sigue sin remoto (ADR-001). A GitHub va una copia que arma `herramientas/exportar_github.py` en una carpeta fuera del proyecto, con su propio Git.

- Entra: `proyectos/02_trazo_natural` con imágenes y videos propios, sus herramientas, su investigación y los planes.
- No entra: lo anterior al 2026-11-28, imágenes de Ghibli o de otros autores, láminas que las contienen, datos de entrenamiento, salidas en bruto de los agentes ni redes, salvo la mano de producción.
- Se cambia el nombre de usuario de Windows en las rutas y se quitan menciones a la familia.

## Motivo

El historial local incluye lo anterior al reinicio, que el usuario no quiere subir, y no incluye las imágenes, que sí hacen falta para revisar dibujo.

## Consecuencia

Para actualizar GitHub se corre el guion otra vez y se hace commit en la copia. No se edita nada directamente en ella, salvo `README.md`.
