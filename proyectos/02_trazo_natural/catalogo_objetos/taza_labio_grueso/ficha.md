# Taza de labio grueso

Sale de las dos tazas iguales que reconstruimos en 3D a partir de una imagen de *Arrietty* (G0339 de la galería oficial de libre uso de Ghibli, ghibli.jp/gallery). Se ajustaron por separado y salieron casi iguales; aquí se usa su promedio. Se toman solo las medidas del objeto; el modelo y el dibujo son nuestros y no llevan píxeles de la imagen. [Taza de atrás G0339A](../../estudio_referencias/reconstruccion_v1/G0339A/RESULTADO.md) · [Taza de adelante G0339B](../../estudio_referencias/reconstruccion_v1/G0339B/RESULTADO.md)

## Medidas

- **[MEDIDO en la reconstrucción]** Entre paréntesis, la taza de atrás y la de adelante.
  - Cuerpo recto de **87.4 mm** de diámetro (87.6 y 87.3).
  - **Labio de 10.8 mm** (10.6 y 11.1).
  - Asa de tubo de **12.5 mm** (13.6 y 11.4), que sale **26 mm** (25.8 y 26.0; rango 23 a 32 mm).
  - Unión de arriba del asa a **83 mm** (82.7 y 83.3).
  - Base muy redondeada, de unos **15 mm** (14.9 y 16.5; poco determinado, pero las dos coinciden).
- **[SUPUESTO]** Alto de **95 mm**, porque la escala no sale de una sola imagen.
- **[DECISIÓN DE DISEÑO]**
  - **La forma del asa:** en el dibujo se ve de canto y no se puede medir. Se eligió una curva suave que carga un poco hacia arriba: lo más salido queda a 61 mm (las dos tazas daban 59 y 62, sin certeza).
  - Unión de abajo a 22 mm (17.5 y 26.7: poco determinada).
  - Fondo de 12 mm.
  - Labio redondo: 4.5 mm por fuera y 4.0 mm por dentro, con 2.3 mm planos arriba.
- **Lo que no tiene:** el cuerpo del dibujo es facetado y lleva un adorno en relieve. No se modelaron.

## La banda del labio, como la dibuja Ghibli

- **Esta es la taza de la lección.** En el dibujo, la banda clara de la boca mide casi lo mismo alrededor (5 a 9 px).
- La perspectiva exacta la haría gruesa a los lados y delgada al frente y atrás.
- Ghibli aplasta la elipse de adentro a 0.58–0.73 de su alto geométrico, con las puntas en su lugar.
- Aquí se aplica igual (`banda_pareja`): la banda de enfrente mide 0.65 de la de los lados. Con esta taza y la cámara de 18 a 20° eso aplasta la elipse a 0.63–0.70, como lo medido.
- **Desde el 2026-12-08 (`banda_pareja` = 2), el aplastado se mide en el dibujo**, no con la fórmula fija. La fórmula se pasaba fuera de las tazas de Arrietty (prueba E-01, [README](../../estudio_referencias/prueba_regla_taza/README.md)). Se calibra una vez por altura con el asa de lado y vale para todos los giros. Medido en la hoja a 20°: banda de enfrente entre 0.58 y 0.69 de la de los lados (aplastado 0.91); a 45°, sin aplastar. [MEDIDO]
- Desde unos 40° o más ya no se aplasta nada. [CÁLCULO] [Constructor](../referencias_estudiadas.py)

## Dónde el asa se pega a la taza

- **[DECISIÓN DE DISEÑO]** Se dibuja la orilla donde el tubo del asa sale de la pared, arriba y abajo. Es una arista como las de las cajas: ahí se juntan dos superficies.
- Sin ella, cuando el asa mira a la cámara, los dos contornos del tubo se cortaban en el aire contra el cuerpo.
- La orilla se calcula en el modelo: alrededor del tubo se busca dónde cruza la pared de afuera, y se despega 0.3 mm hacia el aire para que ni el tubo ni la pared la tapen. Se dibuja solo el tramo que la cámara ve. [CÁLCULO] [Constructor](../referencias_estudiadas.py)

## Contra las tazas que ya teníamos

- Por proporción (alto/diámetro 1.09), queda entre nuestra [taza hueca](../taza/ficha.md) (0.82) y el [jarro](../taza_jarro/ficha.md) (1.20).
- Lo que no tenía ninguna es el **labio grueso**: las nuestras tienen pared de unos 6 mm y esta, 10.8 mm. Se ve pesada, de barro o de gres.

## Cámara y comprobación

- La hoja tiene 24 vistas: alturas de 0°, 20° y 45°, en pasos de 45°. La fila de 20° está cerca de la cámara del dibujo de Arrietty (18 a 20°).
- La vuelta gira una vez completa a 45°, en pasos de 22.5°.
- [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Vuelta](vuelta.mp4) · [Resultado](RESULTADO.md)

Desde la raíz del estudio:

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/taza_labio_grueso/guion.json
```
