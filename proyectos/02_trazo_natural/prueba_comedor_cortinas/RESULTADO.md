# Cortinas nuevas para el comedor (2026-12-12)

El usuario vio el comedor de Astra (encargo 41) y lo único que no le gustó fueron las cortinas: el arco de adentro quedó "demasiado circular". Claude hizo dos versiones sin tocar nada más del cuarto.

- [Comparación](lamina_cortinas.png): antes, A y B, desde las dos cámaras.
- **A. Rectas:** [frente](comedor_1_rectas.png) · [alta](comedor_2_rectas.png). Corridas a los lados, sin lazo.
- **B. Amarradas:** [frente](comedor_1_amarradas.png) · [alta](comedor_2_amarradas.png). La tela baja floja, se junta en el lazo y de ahí cae derecha. Es la que recomienda Claude.

## Qué cambió

- **La medida manda.** Cada paño mide 1.27 m de tela a cualquier altura. Donde se junta, los dobleces se hacen más hondos. Así no sale un hueco redondo.
- **Cada doblez es una sola línea.** El programa busca dónde se voltea la tela vista desde la cámara y traza solo la orilla de adelante.

## Comprobaciones

- Largo de la tela por renglón: APROBADA, entre 1261 y 1271 mm (se pidió 1270).
- Lo demás del cuarto no cambió: APROBADA, solo cambian píxeles alrededor de la ventana.
- Repetición: APROBADA, 5 de 5 imágenes idénticas.
- Queda alguna marquita suelta junto al lazo derecho en la toma de frente.
- Elección del usuario: PENDIENTE.

Las versiones 1 a 8 de cada cortina están en `proceso/`.

```powershell
python -I -B proyectos/02_trazo_natural/prueba_comedor_cortinas/generar.py
```
