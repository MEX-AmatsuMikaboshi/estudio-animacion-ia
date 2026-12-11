# Bote exterior redondo con tapa

Bote de plástico con base más estrecha que la boca, tapa desmontable representada en posición cerrada y dos asas laterales con hueco. El cuerpo y la tapa se construyen con perfiles redondeados. Después se añaden las dos asas y el tirador central. El pie es plano.

| Referencia | Medidas publicadas usadas como escala |
|---|---:|
| Rubbermaid Commercial BRUTE de 20 galones, SKU FG262000GRAY | 492,8 × 571,5 × 581,7 mm |
| Tapa BRUTE de 20 galones, SKU FG261960GRAY | 504,7 × 550,7 × 40,6 mm |

El fabricante publica las dimensiones exteriores. [Contenedor, tabla de SKU](https://www.rubbermaidcommercial.com/utility-refuse/brute-containers/brute-vented-containers/) · [Tapa, tabla de SKU](https://www.rubbermaidcommercial.com/utility-refuse/brute-accessories/brute-self-draining-lids/).

[DECISIÓN DE DISEÑO] Se tomó la dimensión menor del cuerpo como diámetro exterior aproximado en la boca. La tapa del modelo es circular y toma la dimensión menor de la ficha. El diámetro de base de 395 mm, el detalle de los filetes y el relieve del tirador son medidas del dibujo. Sus equivalentes en el producto real quedan [SIN VERIFICAR] [DATO NO VERIFICADO]. Las asas alcanzan el ancho de referencia del cuerpo con asas. El cuerpo y la tapa pueden cambiar por separado en `guion.json`, con límites para que sigan ensamblando.

## Regeneración y examen

Desde la raíz del estudio, en CPU:

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/bote_basura/guion.json
```

La hoja contiene 24 vistas a tres alturas. La vuelta gira 360° a media altura, sube y vuelve a girar. El examen mide forma y visibilidad y registra cómo vuelve la imagen después de cada giro. La comparación con OpenSketch mide los trazos de la mano antes del entintado.
