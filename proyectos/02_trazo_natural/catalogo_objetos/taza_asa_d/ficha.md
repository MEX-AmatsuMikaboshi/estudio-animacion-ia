# Taza alta con asa en "D"

Sale de la taza que reconstruimos en 3D a partir de una imagen de *Kiki* (G0267 de la galería oficial de libre uso de Ghibli, ghibli.jp/gallery). Se toman solo las medidas del objeto; el modelo y el dibujo son nuestros y no llevan píxeles de la imagen. [Reconstrucción G0267](../../estudio_referencias/reconstruccion_v1/G0267/RESULTADO.md) · [Índice de la reconstrucción](../../estudio_referencias/reconstruccion_v1/README.md)

## Medidas

- **[MEDIDO en la reconstrucción]**
  - Cuerpo recto de **77 mm** de diámetro, igual arriba que abajo. Es 1.23 veces más alto que ancho.
  - Asa de tubo de **12 mm**, que **sale 30 mm** del cuerpo (rango que encaja casi igual: 28 a 32 mm).
  - Uniones del asa a **84 mm** y a **29 mm** del piso.
  - **Forma en "D":**
    - el brazo de arriba sale casi recto (11° ± 7°), justo abajo de la orilla;
    - el de abajo sube en diagonal (20° ± 16°: la dirección es clara, el ángulo exacto no);
    - lo que más sale va a **65 mm**, arriba del centro entre las uniones (56 mm), así que el asa "carga" hacia arriba.
  - Se usan los cuatro puntos de la curva que dio el ajuste. Cada punto por separado está poco determinado; lo que sí se mide es la forma que hacen juntos.
- **[SUPUESTO]** Alto de **95 mm**, porque la escala no sale de una sola imagen.
- **[DECISIÓN DE DISEÑO]**
  - Pared de 6 mm y fondo de 8 mm. En el dibujo la boca no se ve por dentro, así que el grueso no se pudo medir.
  - Base con redondeo de 3 mm (el ajuste dio 2.6 mm, poco determinado).
  - Labio redondeado de 2.4 mm por fuera y 2.0 mm por dentro, como la taza redonda de la línea v2.

## La banda del labio, como la dibuja Ghibli

- Desde arriba, la boca se dibuja con dos elipses: la orilla de afuera y la de adentro.
- Con la perspectiva exacta, la banda entre ellas queda casi pegada al frente y parece una línea doble.
- En las tazas de Arrietty, Ghibli aplasta la elipse de adentro hacia su centro y deja las puntas en su lugar. Así la banda se lee pareja alrededor. [Taza G0339B](../../estudio_referencias/reconstruccion_v1/G0339B/RESULTADO.md)
- Aquí se aplica la misma regla (`banda_pareja` en el guion): la banda de enfrente mide 0.65 de la de los lados.
- Desde unos 40° o más ya no se aplasta nada, porque la perspectiva ya da una banda pareja. [CÁLCULO] [Constructor](../referencias_estudiadas.py)
- **Desde el 2026-12-08 (`banda_pareja` = 2), el aplastado se mide en el dibujo**, no con la fórmula fija. La fórmula se pasaba fuera de las tazas de Arrietty (prueba E-01, [README](../../estudio_referencias/prueba_regla_taza/README.md)). Se calibra una vez por altura con el asa de lado y vale para todos los giros. Medido en la hoja a 20°: banda de enfrente entre 0.58 y 0.69 de la de los lados (aplastado 0.94); a 45°, sin aplastar. [MEDIDO]

## Dónde el asa se pega a la taza

- **[DECISIÓN DE DISEÑO]** Se dibuja la orilla donde el tubo del asa sale de la pared, arriba y abajo. Es una arista como las de las cajas: ahí se juntan dos superficies.
- Sin ella, cuando el asa mira a la cámara, los dos contornos del tubo se cortaban en el aire contra el cuerpo.
- La orilla se calcula en el modelo: alrededor del tubo se busca dónde cruza la pared de afuera, y se despega 0.3 mm hacia el aire para que ni el tubo ni la pared la tapen. Se dibuja solo el tramo que la cámara ve. [CÁLCULO] [Constructor](../referencias_estudiadas.py)

## Contra las tazas que ya teníamos

- La [taza hueca](../taza/ficha.md) es baja y ancha (alto/diámetro 0.82).
- El [jarro](../taza_jarro/ficha.md) tiene casi la proporción de esta (1.20) y su asa sale lo mismo en proporción.
- La diferencia está en la forma del asa: las dos nuestras tienen asa de elipse y esta una "D" cargada arriba.

## Cámara y comprobación

- La hoja tiene 24 vistas: alturas de 0°, 20° y 45°, en pasos de 45°. A 0° la boca se ve casi como una línea, igual que en el dibujo de Kiki.
- La vuelta gira una vez completa a 45°, en pasos de 22.5°.
- [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Vuelta](vuelta.mp4) · [Resultado](RESULTADO.md)

Desde la raíz del estudio:

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/taza_asa_d/guion.json
```
