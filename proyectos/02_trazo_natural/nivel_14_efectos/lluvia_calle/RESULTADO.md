# Lluvia en la calle

Primero se ve la banqueta seca. Las primeras rayas son pocas y luego se distingue la lluvia cercana, con trazos más largos. Los anillos aparecen en el charco entre el balón y el bote. Al mirar el cuadro completo se ven las salpicaduras breves en la tapa y los dos hilos que bajan del alero. [Video](lluvia_calle.mp4) · [Tira](tira.png) · [Imagen a 1080p](lluvia.png).

- **Apoyos y contactos · APROBADAS.** [MEDIDO] En 193 instantes, los anillos conservaron al menos 12,13 mm dentro de la orilla. Las salpicaduras nacen a 0,35 mm sobre la superficie de la tapa, con un error de cálculo inferior a una millonésima de milímetro. El escurrimiento dibujado queda a partir de 9 mm delante del alero. El balón conserva su sitio y apoya a 0 mm. [Medidas](medidas.json).
- **Video · APROBADA.** [MEDIDO] 98 cuadros a 24 fps, con 49 dibujos sostenidos dos cuadros, a 1 920 × 1 080 en gris neutro. Las dos comprobaciones del tapado coincidieron en 2 607 123 comparaciones. [Medidas](medidas.json).

[DECISIÓN DE DISEÑO] El concreto queda con marcas mates y discontinuas, la tapa de metal recibe arcos pequeños y conserva un reflejo estrecho, y el charco lleva anillos que crecen. El brillo dividido del balón es visible a 1080p y queda sutil en la tira. La lectura de los materiales queda para revisión del usuario. [Fuentes de animación](FUENTES.md).

## Regeneración

Desde la raíz del estudio, en CPU.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_14_efectos/lluvia_calle/generar.py
```
