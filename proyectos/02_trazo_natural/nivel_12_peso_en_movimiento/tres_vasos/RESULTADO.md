# T62 · Tres vasos que caen

Tres planos de cocina con la misma mesa, cámara y caída de 730 mm. El plástico se inclina, rebota dos veces y termina rodando. El vidrio se abre en cinco fragmentos de pared y una base. La taza de metal rebota cerca del piso y conserva una hendidura en su costado.

[Video](tres_vasos.mp4) · [Tira comparativa](tira.png) · [Medidas](medidas.json) · [Fuentes](FUENTES.md).

| Material | Primer rebote | Segundo rebote | Al detenerse |
|---|---:|---:|---|
| Plástico | 168,19 mm | 52,75 mm | Rueda 151 mm y gira 188,1° en la fase de rodado. |
| Vidrio | Se rompe a 1,25 s | Cada pieza pierde altura por separado | Seis piezas. El fragmento que más se levanta alcanza 51,27 mm medidos desde su extremo inferior al piso. |
| Metal | 35,33 mm | 6,53 mm | Queda una abolladura máxima de 10,53 mm en la malla. |

- **APROBADA · Contacto con el piso.** [MEDIDO] Ninguna pieza baja del plano del piso en 2 950 instantes. También se comprobaron las cajas del tablero y las patas de la mesa en esos instantes.
- **APROBADA · Alturas de rebote.** [MEDIDO] Se midió el punto más bajo de cada objeto con la malla rotada en la cima de cada salto.
- **APROBADA · Encuadre.** [MEDIDO] El fragmento de vidrio que más se acerca al borde conserva 52,68 píxeles de margen en 1 920 × 1 080. También se revisaron las mallas completas del plástico y del metal en toda la caída.
- **APROBADA · Exportación.** [MEDIDO] 300 cuadros a 24 fps en 1 920 × 1 080, 150 dibujos expuestos en pares y gris neutro. Hubo 2 166 777 comparaciones de visibilidad y cero desacuerdos.
- **NO EJECUTADA · Reconocimiento del material.** Pendiente una comparación a ciegas de las tres acciones.

[DECISIÓN DE DISEÑO] Los coeficientes de rebote, el tamaño y número de los fragmentos, la forma de la abolladura y el ritmo de cada golpe se eligieron para que la diferencia se lea en línea. Se usó el mismo encuadre en los tres planos para comparar alturas.

```powershell
python -I -B proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/tres_vasos/generar.py
```
