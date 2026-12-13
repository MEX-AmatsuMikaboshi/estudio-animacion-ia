# El comedor después de comer

[Vista de frente](comedor_1.png) · [Vista alta](comedor_2.png) · [Antes y después de la silla](antes_despues_silla.png) · [Plano del paso](proceso/paso/planta.png)

[DECISIÓN DE DISEÑO] Dejé libre el lado largo de la mesa para que se vea cómo la cenefa gira con las puntas del mantel. Hice una silla nueva de tres barrotes con asiento ahuecado y respaldo curvo. Las cuatro tienen distinta posición, veta y desgaste. Una puerta del trastero quedó entreabierta. En la mesa quedan agua, fruta entera y una taza con su plato y cucharita. El piso continúa la duela de la recámara.

Cada carpeta contiene tres vistas, de frente, de costado y desde arriba. [Mesa](mesa/) · [Silla](silla/) · [Trastero](vitrina/) · [Jarra](jarra/) · [Frutero](frutero/) · [Servicio](servicio/).

**Lo que aún me hace dudar.** En la toma alta hay poco fondo que se pueda ver desplazado a través de la jarra. [A 480 px](proceso/cierre/lectura.png) cuesta distinguir el grosor de las puertas de vidrio y separar los platos apilados. La valoración del dibujo queda en manos del usuario.

## Comprobaciones

- **APROBADA** la entrega en CPU. Dos vistas de 1920 × 1080 del mismo montaje, 18 vistas de piezas de al menos 1600 px por lado y una comparación con `silla_barrotes` del catálogo. La [segunda ejecución](repeticion_20261212_142137_946486/) reprodujo los 21 PNG y [camaras.json](camaras.json) byte por byte.
- **APROBADA** la medida del [mantel](proceso/cierre/punta.png). [CÁLCULO] Paño de 204 × 132 cm. Al comparar los cuatro lados y las diagonales de las esquinas con el paño plano, la mayor diferencia fue inferior a 0,32 mm.
- **APROBADA** la prueba de uso. [CÁLCULO] Se comprobaron 24 apoyos en el piso, la loza en sus repisas y ocho recorridos con un círculo de 60 cm de diámetro. Al retirar 62 cm la silla derecha quedan 64 cm libres. Hay 17,9 cm entre el asiento y la faja de la mesa. Se probó el espacio de las piernas con un volumen simplificado.
- **APROBADA** la comprobación del trazo detrás de las dos puertas, la jarra y el agua en ambas vistas. **NO EJECUTADA** una simulación óptica física. El desvío se dibuja por capas.
- **FALLIDA** la primera medida del ruedo. Las ondas añadían tela. Corregido y vuelto a medir. [Pruebas y correcciones](REVISION.md) · [Receta para otro cuarto](RECETA_6.md).

## Fuentes y reproducción

Observé el [comedor de Spiral Atlas, CC BY 3.0](https://opengameart.org/content/visual-novel-house-backgrounds) y las imágenes locales de la galería oficial de Ghibli. **BLOQUEADA** la vista directa de las fotos comerciales. Consulté las fichas y descripciones indexadas, entre ellas las de la [vitrina](https://muebledescanso.com/tienda/vitrina-aparador/619-013-vit-0801.html) y la [jarra](https://abarrot.mx/products/jarra-de-vidrio-soplado-120-oz-modelo-0229-0230). [Criterio previo y fuentes por pieza](CRITERIO.md).

Desde la raíz del estudio, el siguiente comando genera otra copia en una carpeta nueva. Añadir `--comprobar` revisa los originales sin escribir archivos.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_astra_comedor/generar.py
```
