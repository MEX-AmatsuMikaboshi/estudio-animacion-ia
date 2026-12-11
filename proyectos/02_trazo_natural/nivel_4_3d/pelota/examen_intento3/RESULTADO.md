# T16 · La pelota que voltea, intento 3

**T16 cerrada [!].** Se completó el diagnóstico en CPU. La muestra de contornos humanos comparables quedó por debajo del mínimo fijado para probar un cambio en desarrollo. El último examen completo fue el del intento 2 y quedó FALLIDO. Por indicación del director, la próxima vuelta pasa a T17, cilindro, cono y pirámide.

## Qué se midió

[MEDIDO] `medir_borde.py` reprodujo la medición original. Dentro de 112 bocetos de ocho personas de referencia, se hallaron seis trazos de apoyo casi circulares en cinco bocetos. Ningún otro trazo etiquetado como silueta suave o contorno firme coincidió lo suficiente con esos círculos. En las 30 pelotas del intento 2 se midieron 1 398 trazos del borde. La mediana por dibujo fue **0,132 diámetros por trazo**, con una mediana de 14 puntos por trazo.

[DECISIÓN DE DISEÑO] Se añadió una segunda medición para aceptar bordes elípticos en perspectiva. Otro trazo del mismo boceto debía recorrer al menos 0,85 vueltas para servir como apoyo geométrico. El largo se dividió por el diámetro equivalente, que es el perímetro ajustado dividido entre π. Así, una vuelta completa recorre π diámetros tanto en un círculo como en una elipse. Se conservaron las personas de referencia y se dejaron reservadas las de control. [OpenSketch, Gryaditskaya y colaboradores](https://repo-sam.inria.fr/d3/OpenSketch/)

[MEDIDO] `medir_borde_eliptico.py` halló 55 apoyos elípticos en 29 bocetos. Los resultados de las parejas que siguieron el mismo borde están en `medicion_eliptica.json`. La mediana da el mismo peso a cada dibujo.

| Grupo | Bocetos | Personas | Trazos | Mediana en diámetros |
|---|---:|---:|---:|---:|
| Pelotas del intento 2 | 30 | — | 1 398 | 0,132 |
| Diseñadores, tolerancia del 3 % | 4 | 4 | 8 | 0,193 |
| Diseñadores, tolerancia principal del 5 % | 8 | 6 | 13 | 0,193 |
| Diseñadores, tolerancia del 7 % | 9 | 6 | 18 | 0,285 |
| Diseñadores, bordes más circulares al 5 % | 1 | 1 | 2 | 0,223 |

La muestra principal dio tramos medianos un **46 % más largos** que los de la pelota. Incluye contornos parciales de objetos en perspectiva. En esa muestra, tres de 13 trazos se contaron como repasos (23 %), frente al 47 % de los trazos de la pelota, según la misma regla de proximidad a trazos anteriores. Solo un boceto aportó parejas entre los bordes más redondos. Con esa muestra queda abierta la pregunta de cuánto conviene alargar los tramos de la esfera o reducir sus repasos.

## Estado de las pruebas

- **APROBADA · Verificación de la medición.** El ajuste recuperó una elipse sintética girada, rechazó un apoyo incompleto y distinguió un arco coincidente de otro desplazado. Las medianas y los tamaños de muestra coinciden con los datos guardados.
- **FALLIDA · Condición para pasar a desarrollo.** El filtro del 3 % dio cuatro bocetos y el grupo más circular, uno. Las dos comparaciones requerían ocho como mínimo.
- **NO EJECUTADAS · Variante de desarrollo y nuevo examen de forma, perspectiva, naturalidad, juez y hoja a ciegas.** Tampoco se pidió revisión externa.
- **FALLIDA · Último examen completo (intento 2).** Juez 84,5 % con meta ≤ 60 %. Lectura local a ciegas 20/24, con pistas de contenido. Forma media 1,11 %, naturalidad 84,9, ecuador y meridiano 29/30 dentro de 5°, eje 30/30. [Resultado del intento 2](../examen_intento2/RESULTADO.md).

En la [gráfica](longitud_del_borde.png), las muestras humanas quedan a la derecha de la pelota. Las filas de cuatro y un boceto muestran dónde falta respaldo. En la [tira del intento 2](../examen_intento2/tira_pelota.png), el meridiano se estrecha al llegar al frente y vuelve a abrirse al girar. Se ven repasos que engrosan la silueta. Las dos mitades de la cruz tienen un tono parecido y cuesta saber cuál pasa por delante. El [GIF](../examen_intento2/pelota_volteando.gif) conserva sus 16 cuadros legibles.

## Reproducción en CPU

Desde `proyectos/02_trazo_natural/nivel_4_3d/pelota/`:

```powershell
python -I ../../nivel_2_figuras/cpu.py examen_intento3/medir_borde.py
python -I ../../nivel_2_figuras/cpu.py examen_intento3/medir_borde_eliptico.py
python -I examen_intento3/hoja_medicion.py
```
