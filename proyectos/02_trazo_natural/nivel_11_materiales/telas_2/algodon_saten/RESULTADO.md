# Algodón de sábana y satén de seda

La lámina conserva las cinco telas sobre la silla de T49. Los cuatro acercamientos de abajo muestran cómo cambian el algodón y el satén con la misma postura de cada paño y el mismo encuadre. [Lámina corregida](cinco_telas_corregidas.png) · [Lámina anterior](../cinco_telas.png).

[DECISIÓN DE DISEÑO] El algodón de tejido plano lleva arrugas cortas y suavemente curvadas, separadas entre sí, más la costura cerca de la orilla. Para el satén de seda se dibujaron tres pliegues largos y lisos. A su lado, trazos interrumpidos dejan franjas claras que sugieren brillo. Cotton Incorporated describe la superficie lisa y lustrosa del satén y cita las sábanas entre los usos del tejido plano. La dibujante miyuli relaciona el brillo más marcado con las superficies lisas. [CottonWorks](https://cottonworks.com/learning-hub/weaving/basic-woven-fabric-designs/) · [miyuli en Clip Studio](https://www.clipstudio.net/how-to-draw/archives/157926).

- **Geometría y visibilidad · APROBADAS en las poses finales.** [MEDIDO] Cero cruces de malla y cero desacuerdos en 74 174 comparaciones de visibilidad. Se ven las siete guías de arruga del algodón, de 65,9 a 91,0 mm, y los tres pliegues largos del satén, de 307,6 a 327,3 mm. Los seis trazos de brillo también son visibles. Las longitudes se midieron sobre la tela simulada. [Medidas](medidas.json).
- **Identificación a ciegas · NO EJECUTADA.** La diferencia en longitud y curva se ve en la ampliación. Queda por comprobar si esas señales alcanzan para reconocer las telas sin sus nombres.

## Regeneración

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_11_materiales/telas_2/algodon_saten/generar_comparacion.py
```
