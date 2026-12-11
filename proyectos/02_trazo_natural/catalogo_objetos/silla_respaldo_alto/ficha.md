# Silla de comedor rústica de respaldo alto e inclinado

Sale de la silla que reconstruimos en 3D a partir de un fondo de *Arrietty* (imagen G0319 de la galería oficial de libre uso de Ghibli, ghibli.jp/gallery). Se toman solo las medidas del objeto; el modelo y el dibujo son nuestros y no llevan píxeles de la imagen. [Reconstrucción G0319](../../estudio_referencias/reconstruccion_v1/G0319/RESULTADO.md) · [Índice de la reconstrucción](../../estudio_referencias/reconstruccion_v1/README.md)

## Medidas

- **[MEDIDO en la reconstrucción]**
  - Alto total de **1081 mm** (±32).
  - Respaldo inclinado **10°** hacia atrás.
  - Fondo del asiento de **440 mm**.
  - Tabla de arriba de **119 mm** de alto.
  - Riel con su centro a **696 mm** del piso.
  - Las patas de atrás se abren hacia atrás **43 mm** en el piso (unos 6°). La silla se ve de lado, así que esto sí se ve, aunque con margen amplio (±24 mm).
- **[SUPUESTO]**
  - Asiento a **450 mm** del piso, porque la escala no sale de una sola imagen.
  - Ancho del asiento de **438 mm**. La imagen ve la silla de lado y no da el ancho; se completó con la proporción fondo/ancho de la silla de Kiki G0256 (0.90).
- **[DECISIÓN DE DISEÑO]** Para lo que la imagen deja poco determinado:
  - patas de 40 mm adelante y de 42 × 50 mm atrás, que adelgazan a 0.85 en el piso;
  - postes que adelgazan a 0.8 arriba;
  - asiento de 34 mm de grueso, con 12 mm de vuelo al frente y a los lados;
  - faldón de 55 mm;
  - tabla de 22 mm de grueso, riel de 60 × 22 mm y tablilla de 48 × 18 mm.
  - Las patas de adelante van rectas. La apertura hacia los lados que dio el ajuste (53 ± 54 mm) no es dato.

## Cómo se construye

1. Asiento de madera con vetas, montado sobre el faldón.
2. Patas de adelante rectas.
3. **La pata de atrás y el poste son una sola pieza que se dobla bajo el asiento:** abajo se abre hacia atrás y arriba se inclina 10°. Así lo dibujó el dibujante: el poste sigue a la pata.
4. Tabla de arriba, riel y tablilla del centro, entre los postes y con su misma inclinación. La tabla lleva vetas en la cara de enfrente.
5. Todas las piezas tienen cantos redondeados (línea digital v2). Sus tapas quedan horizontales: las patas pisan parejo aunque se abran.

## Contra las sillas que ya teníamos

- La [silla de barrotes](../silla_barrotes/ficha.md) mide 900 mm de alto y su respaldo es recto.
- Esta llega a 1081 mm y su respaldo se inclina 10°, con las patas de atrás abiertas.
- Es la más alta del catálogo: el respaldo sube 631 mm sobre el asiento.

## Cámara y comprobación

- La hoja tiene 24 vistas: alturas de 2°, 19° y 37°, en pasos de 45°.
- La vuelta gira una vez completa a 37°, en pasos de 22.5°.
- [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Vuelta](vuelta.mp4) · [Resultado](RESULTADO.md) · [Constructor](../referencias_estudiadas.py)

Desde la raíz del estudio:

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/silla_respaldo_alto/guion.json
```
