# T76 · La regadera y la maceta

La regadera se inclina sobre dos margaritas. El riego alcanza primero un pétalo de la flor baja, después una hoja y luego la tierra. Las puntas ceden y regresan. Una trama de rayas cortas muestra cómo avanza la humedad, y el agua que sobra sale por un agujero cerca de la base y se junta en el plato.

[Video](regadera.mp4) · [Imagen](regadera.png) · [Tira de ocho cuadros](tira.png) · [Medidas](medidas.json) · [Fuentes](FUENTES.md)

## Comprobaciones del modelo

| Prueba | Estado y alcance |
| --- | --- |
| Impactos del chorro | **APROBADA** en el modelo. [MEDIDO] De los 63 paquetes, 17 chocaron con el pétalo, 20 con la hoja y 26 llegaron directo a tierra. El mayor error entre la trayectoria y la superficie deformada fue de 0,064 mm. |
| Flexión y regreso | **APROBADA** en las dos puntas medidas. [MEDIDO] El pétalo bajó 24,95 mm y la hoja 33,44 mm. Sus bases quedaron fijas y las puntas volvieron a menos de 0,001 mm de su posición inicial al final. |
| Drenaje | **APROBADA** para el modelo de 1 280 instantes y tres trayectorias a través del agujero. [MEDIDO] El agua se ve salir entre 2,48 y 3,73 s. Entraron 113,4 ml en el cálculo, quedaron 54,0 ml en la tierra y 59,4 ml llegaron al plato. Cada trayectoria termina a 1,0 mm del fondo del plato. |
| Video y visibilidad | **APROBADA** en el archivo exportado. [MEDIDO] 5,33 s, 1 920 × 1 080, 128 cuadros a 24 fps con 64 dibujos y crominancia neutra. Hubo 17 212 836 comparaciones de visibilidad y cero desacuerdos. |

En la tira se distingue la inclinación antes de que salga agua, el arco que llega a la flor baja y la rama que baja hasta la hoja. A los 2,75 s coinciden la trama de la tierra y el desagüe. En el último cuadro queda la poza y la trama ocupa más superficie. La flexión fina se aprecia mejor en el video a tamaño completo.

[DECISIÓN DE DISEÑO] La regadera gira sobre el banco. La animación exagera la flexión para que se lea en el plano. La absorción, la expansión de la trama y el retraso de la descarga se ajustaron para contar el riego dentro de una sola toma. El volumen y las medidas se refieren al modelo dibujado.

## Regenerar

Desde la raíz del estudio, en PowerShell y con las dependencias ya instaladas.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/escalon_3_organico/regadera/generar.py
```
