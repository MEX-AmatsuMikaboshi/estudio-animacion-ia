# El parque con viento

En el plano general se ven el árbol del escalón 3, la banca de madera y acero, el bote, el camino de concreto y unos manojos de pasto. Al acercarse la cámara, se ven mejor las dos hojas que ladean al caer y el balón que toca la pata delantera de la banca. En esa toma se cortan parte de la copa y el bote. [Plano general](parque.png) · [Video de 3,75 s](parque_viento.mp4) · [Tira de ocho cuadros](tira.png).

- **Contacto y apoyos · APROBADA dentro del modelo.** [MEDIDO] En 884 instantes, a 240 Hz más las poses clave, se detectaron cero cruces. El balón recorrió 2 345,8 mm con un error de rodadura inferior a 10⁻¹² mm. Tocó la cara plana de la pata a los 2,50 s y quedó apoyado en el concreto. La banca y el bote quedaron a 0 mm del suelo. [Medidas](medidas.json) · [Criterio](criterio.md).
- **Caída de las hojas · APROBADA para separación y apoyo.** [MEDIDO] Las hojas tocaron el suelo a los 2,70 s y 3,05 s. En los instantes medidos conservaron al menos 412,63 mm de separación de la banca, el bote y el balón. El plano de salida de cada hoja la separa también del árbol. [Medidas](medidas.json) · [Cálculo](viento.py).
- **Video y visibilidad · APROBADAS.** [MEDIDO] 90 cuadros a 1920 × 1080 y 24 fps. Cada dibujo se expone en dos cuadros. Hubo cero desacuerdos de visibilidad en 21 198 925 comparaciones de los 38 dibujos auditados. Los siete dibujos finales reutilizan la pose de reposo. [Medidas](medidas.json).
- **Lectura de materiales y peso · Propuesta para revisar.** [DECISIÓN DE DISEÑO] El giro y la deriva de las hojas están animados a partir del ejercicio anterior con papel. En esta toma el golpe corta el movimiento del balón sin rebote. El contraste de ritmo es una decisión del plano. [Banca del catálogo](../../catalogo_objetos/banca_parque/RESULTADO.md) · [Prueba del papel y el libro](../../nivel_12_peso_en_movimiento/RESULTADO.md).

La misma vuelta incluye el antes y después del algodón y el satén en la lámina de las cinco telas. [Comparación de las telas](../../nivel_11_materiales/telas_2/algodon_saten/RESULTADO.md).

## Regeneración

Desde la raíz del estudio, en CPU.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_10_escenas/parque_viento/generar.py
```
