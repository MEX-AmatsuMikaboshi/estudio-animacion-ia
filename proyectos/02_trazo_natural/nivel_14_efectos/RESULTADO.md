# T53 · Agua y vapor en la cocina

Dos estudios de efectos en línea v2 y gris neutro. Los objetos vienen de la cocina y del catálogo del estudio. Las notas de Gilland, Yoshida e Inoue están en [Fuentes](FUENTES.md).

| Plano | Qué mirar | Archivos |
|---|---|---|
| El grifo llena un vaso | Se inclina la palanca, cae un chorro de dos líneas y aparecen una pequeña salpicadura y unas ondas. El nivel sube dentro del vaso y queda visible tras el cierre. | [Video](agua/agua.mp4) · [Tira](agua/tira.png) · [Medidas](agua/medidas.json) |
| Vapor de una taza | Las volutas cortas nacen por encima de la taza. Se tuercen al subir y se fraccionan en líneas más finas a medida que se deshacen. | [Video](vapor/vapor.mp4) · [Tira](vapor/tira.png) · [Medidas](vapor/medidas.json) |

- **Agua.** [MEDIDO] En 821 muestras el nivel subió **92 mm** y terminó **24 mm** por debajo del labio del vaso. El chorro se acorta tras el cierre hasta desaparecer. El arco del grifo y la trayectoria hasta el vaso se ven en el mismo plano.
- **Vapor.** [MEDIDO] Se emitieron **siete volutas**. Sus líneas llegaron hasta **213,7 mm** por encima del labio de la taza. La taza del catálogo conserva su apoyo sobre la mesa.
- **Pruebas de video APROBADAS.** [MEDIDO] Se decodificaron **84** cuadros de agua y **88** de vapor, todos a 24 fps y en gris neutro. Los pares fueron idénticos. El cálculo de visibilidad dio **cero desacuerdos** en 28 368 163 comparaciones. Abrí las dos tiras y comprobé que el nuevo ángulo del vapor aleja las líneas altas del tirador que aparecía detrás.
- [DECISIÓN DE DISEÑO] Las duraciones y amplitudes se eligieron para que el agua y el vapor se entiendan con pocas líneas. El agua se lee a través del contorno del vaso. Para el vapor se dibujaron cortes de distintos largos y una línea fina con la superficie del té. La lectura del usuario sigue pendiente.

## Regenerar desde la raíz del estudio

Cada comando genera el MP4 a 1920 × 1080, su tira de ocho dibujos y las medidas. Se entinta en CPU, un plano por proceso.

```powershell
$p = 'proyectos/02_trazo_natural/nivel_14_efectos'
python -I -B -X utf8 "$p/generar.py" agua
python -I -B -X utf8 "$p/generar.py" vapor
```
