# T46 · Materiales y peso en tres lugares

Las tres escenas están dibujadas a 1920 × 1080, en línea v2 y en gris neutro. Cada comparación usa la cámara del fotograma central de su escena de origen. La recámara parte de la cama, el buró y la silla de T45.

| Lugar | Qué mirar | Comparación | Imagen a 1080p |
|---|---|---|---|
| Baño | La toalla se dobla sobre la barra. El vaso tiene un canto inferior fino y dos reflejos cortos. | [Antes y después](bano/antes_y_despues.png) | [Baño](bano/bano.png) |
| Cocina | El mantel cae por delante y los costados, con un pico en la esquina. La veta se ve en las patas y cada jaladera tiene un reflejo longitudinal. | [Antes y después](cocina/antes_y_despues.png) | [Cocina](cocina/cocina.png) |
| Recámara | Un paño deja libre más de media ventana. El vidrio conserva reflejos suaves y la veta sigue la dirección de los tableros del buró y el ropero. | [Antes y después](recamara/antes_y_despues.png) | [Recámara](recamara/recamara.png) |

## Qué se probó en las escenas

| Prueba en la pose final | Baño | Cocina | Recámara |
|---|---:|---:|---:|
| Triángulos de tela | 1 320 | 2 088 | 1 152 |
| Cruces de la tela consigo misma | 0 | 0 | 0 |
| Triángulos de tela dentro de un sólido | 0 | 0 | 0 |
| Comparaciones de visibilidad | 99 752 | 589 240 | 368 119 |
| Desacuerdos de visibilidad | 0 | 0 | 0 |
| Trazos visibles de madera, metal y vidrio recién añadidos | 5 | 21 | 29 |

- **APROBADA en las tres poses finales.** [MEDIDO] La toalla baja 384,8 mm desde la barra y el mantel, 331,7 mm desde el tablero hasta su punto más bajo. La cortina ocupa 945,6 mm de alto. El mantel toca el servicio en 596 puntos de las huellas de apoyo. El mayor error de altura fue menor de 0,001 mm. La forma de los dos grifos se comprobó con los mismos vértices de sus versiones v2. [Medidas del baño](bano/medidas.json), [medidas de la cocina](cocina/medidas.json), [medidas de la recámara](recamara/medidas.json).
- [MEDIDO] La primera pose del mantel tuvo nueve cruces propios y ocho triángulos dentro de la taza delantera. Se dio espacio a la caída alrededor de las esquinas y se restituyeron los nodos fijos al nivel de apoyo después de suavizar. El estiramiento del 95 % de las aristas de la malla quedó dentro del 6,7 % y el máximo alcanzó el 34,0 %. La prueba de contacto se aplicó a las poses asentadas y los fotogramas son fijos.
- [DECISIÓN DE DISEÑO] Los brillos cortos de los grifos y las jaladeras siguen la dirección de la superficie. Los reflejos del vidrio van con trazos delgados y la madera lleva pocas vetas por cara. La forma de los grifos, las cámaras y los objetos de origen se toman de sus escenas existentes. Para la caída se reutilizó la simulación y el recorte contra sólidos de T45. [Resultado de T45](../RESULTADO.md), [código de las telas](telas_lugares.py), [código de las guías](materiales.py).

## Lectura a ciegas

Se hicieron tres consultas independientes por caja, una imagen por consulta. El modelo recibió la misma lista de cuatro materiales en distinto orden y pudo contestar «dudoso». La clave quedó en un archivo separado. La lectura mide qué distingue un modelo en estas cuatro imágenes. [Hoja sin rótulos](a_ciegas/muestrario_sin_rotulos.png), [clave](a_ciegas/clave.json), [programa](ciegas.py).

| Muestra original de T45 | Gemma 4 de 12B | Gemma 3 de 4B |
|---|---:|---:|
| Madera | 3/3 | 3/3 |
| Vidrio | 3/3 | 3/3 |
| Tapizado | 0/3 | 3/3 |
| Metal | 0/3 | 0/3 |
| **Total** | **6/12** | **9/12** |

- **Lectura a ciegas APROBADA en ejecución.** [MEDIDO] Gemma 4 respondió «dudoso» tres veces ante el tapizado. En el metal leyó vidrio dos veces y «dudoso» una vez. Gemma 3 llamó vidrio dos veces al metal y madera una vez. El resultado del tapizado cambia según el modelo. [Respuestas de Gemma 4](a_ciegas/respuestas.json), [respuestas de Gemma 3](a_ciegas/respuestas_gemma3.json).
- [DECISIÓN DE DISEÑO] Se reforzó la caja de metal con una pestaña doblada alrededor de la tapa, remaches ranurados, borde más firme y bandas de reflejo rectas. Se conservó la escala y la vista para la nueva consulta. [Metal antes y después](metal_antes_y_despues.png).
- **Reconocimiento del metal reforzado FALLIDO.** [MEDIDO] Se usaron las mismas semillas y opciones de respuesta de la caja original. Gemma 4 quedó en 0/3 y pasó a responder «dudoso» las tres veces. Gemma 3 acertó 1/3 y en las otras dos respondió «madera». El cambio en los cantos y reflejos todavía deja el metal ambiguo. [Repetición con Gemma 4](a_ciegas/respuestas_metal_v2.json), [repetición con Gemma 3](a_ciegas/respuestas_metal_v2_gemma3.json).

## Regenerar desde la raíz del estudio

```powershell
$p = 'proyectos/02_trazo_natural/nivel_11_materiales/lugares'
python -I -B -X utf8 "$p/generar.py" todos
python -I -B -X utf8 "$p/ciegas.py" preparar
python -I -B -X utf8 "$p/metal.py"
```

`generar.py` también acepta `bano`, `cocina` o `recamara` para repetir una escena en CPU. Se entinta una escena por proceso. `medidas.json` conserva la pose de cámara, cada contacto comprobado y los trazos nuevos que llegaron a la imagen.

La lectura usa una instancia efímera de Ollama con una consulta en paralelo. Restringir el paralelismo reduce el contexto que el servidor reserva. Los primeros intentos se interrumpieron por falta de memoria o porque el proyector de visión no podía cargar con el tamaño del lote. Para Gemma 4 funcionó usar CPU, desactivar el repaquetado de pesos y aumentar el lote de 32 a 128 tokens. `-Modelo gemma3:4b` repite la lectura auxiliar. `-Accion repetir` comprueba el metal de la segunda lámina. Cada tanda conserva las respuestas terminadas si llega al límite de cinco minutos del vigilante. [Registro del vigilante](a_ciegas/vigilante_acotado.csv), [configuración de memoria de Ollama](https://docs.ollama.com/faq#how-does-ollama-handle-concurrent-requests).

```powershell
python -I -B -X utf8 herramientas/trazo_vigilante.py --csv "$p/a_ciegas/vigilante_acotado.csv" --max-minutos 5 -- powershell.exe -NoProfile -File "$p/ciegas_acotado.ps1" -Modelo gemma4:12b -CapasGpu 0
```
