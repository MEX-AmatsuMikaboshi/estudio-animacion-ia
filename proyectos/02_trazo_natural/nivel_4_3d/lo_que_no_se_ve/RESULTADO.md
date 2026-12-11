# T21 · El cubo con la carita feliz

La carita se estrecha al girar, se esconde cuando el cubo le da la espalda a la cámara y reaparece en la misma cara. En la prueba de dos cubos, el que pasa por delante tapa primero parte de la marca y después la tapa entera. Al subir la cámara, se llegan a ver los extremos de la boca mientras el centro sigue detrás del cubo pequeño.

| Prueba | Video | Cuadros | Lo que se ve |
|---|---|---:|---|
| Vuelta a altura fija | [MP4](vuelta_360.mp4) · [GIF](vuelta_360.gif) | 61 | 28 cuadros de frente y 33 de espaldas. |
| Vuelta con la cámara subiendo | [MP4](camara_subiendo.mp4) · [GIF](camara_subiendo.gif) | 61 | La cámara sube de 11° a 65° y luego vuelve. Hay 26 cuadros de frente y 35 de espaldas. |
| Dos cubos | [MP4](dos_cubos.mp4) · [GIF](dos_cubos.gif) | 77 | 27 cuadros libres, 45 parcialmente tapados y 5 totalmente tapados. En 5 cuadros se ve a ambos extremos de un trazo mientras su centro queda tapado. |

Mira la [tira de momentos clave](tira.png). Los dos dibujos del cuadro 34 dejan comparar el [recorte del pincel](tapado_parcial.png) y la [marca oculta en tinta tenue](tapado_construccion.png).

## Examen fijado antes de dibujar

| Prueba | Estado | Resultado |
|---|---|---|
| Orientación y visibilidad | APROBADA | [MEDIDO] Acuerdo en los 199 cuadros y en las 72 765 muestras de los tres trazos. El recorrido por pasos también coincidió en 1 127 rayos. |
| Tinta recortada al ancho del pincel | APROBADA | [MEDIDO] 0 píxeles firmes fuera de la franja permitida de 1 px. Dentro de la franja hubo 142 píxeles con centro del lado oculto. El modo normal emitió 0 tinta tenue. En construcción la opacidad tenue máxima fue 72 de 255, un 28,2 %. |
| Regreso a la misma cara | APROBADA | [MEDIDO] Error máximo entre los 80 puntos del dibujo al repetir la cámara de 6,4 × 10⁻¹⁴ px, equivalente a 2,4 × 10⁻¹⁴ % del lado proyectado frente al límite de 1 %. Los tres trazos volvieron completos. |
| Marca asimétrica y cara de canto | APROBADA | [MEDIDO] Error máximo de 5,7 × 10⁻¹⁴ px en el control de orientación. De canto hubo 0 píxeles de la marca. |
| Juez y revisión externa | NO EJECUTADAS | Este examen comprueba el dibujo en perspectiva, el recorte y el regreso de la calcomanía. |

La boca quedó fuera del margen de la mano con la primera escala probada. Pasó al darle una segunda escala. El primer recorrido de los dos cubos comenzaba con parte de la marca tapada. Amplié el giro para poder comprobar la reaparición completa al repetir la cámara, con el mismo criterio. En la primera tira la boca se confundía con la arista del cubo delantero. Usé tinta marrón para la marca en la versión que se entrega. [DECISIÓN DE DISEÑO]

Al abrir los dibujos, vi que algunos repasos del cubo son gruesos y que las guías azules cruzan la cara. Los ojos son pequeños y la sonrisa se lee mejor en las vistas de frente. La mano v15 c3 dibujó los tres trazos de la calcomanía. La construcción y el contorno de los cubos se volvieron a dibujar en cada cuadro con la mano del director y su respaldo habitual para trazos cortos. [MEDIDO] [Coordenadas, presión y tiempo de la marca](trazos_en_la_cara.json).

La versión del director que lee estas marcas está documentada en [GUION_V2.md](GUION_V2.md). El [criterio](criterio.md), el [resultado numérico](examen.json) y los datos cuadro por cuadro de la [vuelta fija](vuelta_360_cuadros.json), la [subida](camara_subiendo_cuadros.json) y los [dos cubos](dos_cubos_cuadros.json) quedan junto a los videos.

Para regenerar las tres pruebas desde la raíz del estudio, en CPU:

```powershell
python -I proyectos/02_trazo_natural/nivel_4_3d/lo_que_no_se_ve/examen.py
```
