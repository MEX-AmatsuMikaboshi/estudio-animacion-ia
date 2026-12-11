# Calcomanías para el director

Usa [cubo.json](cubo.json) como ejemplo. La lista `calcomanias` es opcional. Cada entrada tiene:

| Campo | Qué indica |
|---|---|
| `pieza` | El nombre de una caja del guion. |
| `cara` | `frente`, `detras`, `derecha`, `izquierda`, `arriba` o `abajo`, medidas en la caja antes de girarla. |
| `centro` | Posición en esa cara. `[0, 0]` es el centro. El primer valor crece hacia la derecha y el segundo hacia arriba, mirando desde fuera. |
| `tam` | Ancho y alto como proporción de la cara. `[0.6, 0.5]` ocupa 60 % del ancho y 50 % del alto. |
| `trazos` | Lista de líneas. Cada línea contiene puntos `[u, v]` en orden de dibujo, entre −0,5 y 0,5 en ambos ejes. |

[DECISIÓN DE DISEÑO] La mano dibuja cada marca una vez con una semilla fija y guarda sus puntos, presión y tiempo. La cámara y el giro de la caja cambian dónde aparecen esos puntos. La tinta se recorta en cada cuadro, incluso si el cubo que tapa solo cruza el centro de un trazo.

Desde la raíz del estudio:

```powershell
python -I herramientas/trazo_director_v2.py dibujar proyectos/02_trazo_natural/nivel_4_3d/lo_que_no_se_ve/cubo.json --salida proyectos/02_trazo_natural/nivel_4_3d/lo_que_no_se_ve/dibujo_inicio.png
python -I proyectos/02_trazo_natural/nivel_4_3d/lo_que_no_se_ve/examen.py
```

Puedes añadir `--construccion` a `dibujar` o `vuelta` para ver las partes ocultas de la calcomanía en tinta tenue. La prueba de los tres giros está en [examen.py](examen.py).
