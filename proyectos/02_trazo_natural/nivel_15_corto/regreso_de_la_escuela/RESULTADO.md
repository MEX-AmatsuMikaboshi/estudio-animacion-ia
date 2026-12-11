# T79 · Regreso de la escuela

El corto pasa del salón vacío a la estación, entra a la tiendita y termina con la ropa al viento. El borrador, el periódico y la lata marcan el paso entre los lugares. El plano final deja tiempo para ver cómo vuelve la toalla después de la ráfaga.

[Video en 1080p](regreso_de_la_escuela.mp4) · [Copia ligera en 1080p](regreso_de_la_escuela_ligero.mp4) · [Guion gráfico](guion_grafico.png) · [Guion y fuentes](GUION.md) · [Medidas](medidas.json).

| Prueba | Resultado |
|---|---|
| Formato | **APROBADA.** [MEDIDO] Ambas copias duran 17,33 s. Tienen 416 cuadros a 24 fps en 1920 × 1080, 208 pares de exposición idénticos y gris neutro en todos los cuadros. |
| Cortes | **APROBADA.** [MEDIDO] Se compararon los cuadros iniciales y finales de los cinco fragmentos con sus originales. La mayor diferencia media en la escala de gris de 0 a 255 fue de 0,056 en el video principal y 0,203 en la copia ligera, al comparar a 256 × 144. El corte interno de la tiendita se comprobó visualmente entre los cuadros 231 y 232, contando desde cero. |
| Tamaño | **APROBADA.** [MEDIDO] La copia ligera ocupa 28 607 385 bytes, por debajo de 30 MB. El video principal ocupa 55 136 452 bytes. |

En los cuadros a ambos lados del primer corte, el pizarrón del aula da paso a su repisa con el borrador al centro. El tren sale y el papel queda en el andén antes del corte a la tienda. El plano cercano de la lata muestra la anilla y termina con la lata junto al mostrador. El encuadre fijo del tendedero permite ver el cambio entre la ráfaga y el reposo.

[DECISIÓN DE DISEÑO] El dibujo general del salón se sostuvo al inicio. Se recortaron la entrada y la espera final del tren para concentrar el paso y la reacción del papel. Los dos MP4 se montaron a partir de material de la escuela de trazo. [Aula](../../nivel_9_fondos/salon/RESULTADO.md) · [Borrador](../../nivel_14_efectos/gis/RESULTADO.md) · [Estación](../../nivel_10_escenas/estacion/RESULTADO.md) · [Tiendita](../../nivel_10_escenas/tiendita/RESULTADO.md) · [Tendedero](../../nivel_12_peso_en_movimiento/tendedero/RESULTADO.md).

Desde la raíz del estudio, este comando vuelve a montar los videos y a levantar las medidas. Con `--guion` genera el guion gráfico.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_15_corto/regreso_de_la_escuela/generar.py
```
