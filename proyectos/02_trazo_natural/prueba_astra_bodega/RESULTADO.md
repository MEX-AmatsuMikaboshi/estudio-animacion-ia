# La bodega

[Desde la entrada](bodega_1.png) · [Desde arriba](bodega_2.png) · [Las dos a 480 px](proceso/cierre/lectura.png) · [Antes y después del anaquel y la caja](antes_despues_anaquel.png)

Las dos cámaras miran el mismo cuarto a 1920 × 1080. Dibujé a línea negra sobre blanco. El suavizado se limita al borde de los trazos. Hay [quince vistas de las piezas](proceso/cierre/angulos.png), tres por carpeta y al menos 1760 px en el lado corto.

[DECISIÓN DE DISEÑO] Elegí una [bicicleta urbana de una velocidad](bicicleta/01_frente.png) recargada en el muro, una [escalera de tijera abierta](escalera/02_costado.png) y una [caja abierta](herramientas/03_arriba.png) con pinzas, llave, desarmador y cinta. El [anaquel de cinco repisas](anaquel/01_frente.png) lleva seis [cajas de cartón](carton/03_arriba.png) con distintos golpes, tapas y cierres. Entre ellas quedaron trastes, cuadernos y una maleta. El papalote, las botas y el balón dejan ver algo de la familia. El piso es cemento continuo.

**Lo que todavía me hace dudar.** Desde la entrada, la charola queda casi de canto y un poste oculta un asa de la olla. Se entienden mejor en la segunda vista y en el [detalle de las herramientas](proceso/cierre/charola.png). A 480 px veo primero la bicicleta y luego el anaquel. Tú decides si la escena convence.

## Comprobaciones

- **APROBADA** [CÁLCULO] La [cadena](proceso/cierre/cadena.png) cierra con 100 eslabones de 12.7 mm en un plano. Los pedales están opuestos. Al girar 12° se mueven juntos manubrio, horquilla y rueda delantera. Ambas llantas tocan el piso y el puño toca la pared. Se dibujan 32 rayos por rueda de cerca y 16 en el cuarto.
- **APROBADA** [CÁLCULO] Cuatro apoyos en escalera y anaquel, diez cargas sobre sus repisas y siete recorridos para un círculo de 60 cm de diámetro. [Medidas y cámaras](camaras.json).
- **APROBADA** la revisión a tamaño completo, en recortes y en pequeño. Conservé las [pruebas fallidas y correcciones](REVISION.md). Para la comparación usé los guiones originales del catálogo sin modificarlos.
- **APROBADA** la repetición en un procesador lógico, con la GPU desactivada para el dibujo. Coincidieron byte por byte los 18 PNG y el registro de cámaras.
- **NO EJECUTADA** una prueba física de pedaleo o frenado. Las comprobaciones corresponden a la geometría del dibujo.

## Fuentes y repetición

**BLOQUEADA** la vista directa de las fotos externas. Consulté fichas y descripciones de [bicicleta](https://jitensha.fr/en/pages/technologie-single-speed), [paso de cadena](https://www.sheldonbrown.com/gloss_ch.html), [escalera](https://www.elferretero.com.mx/Carrito/Producto.aspx?NumeroProducto=16743), [caja de herramientas](https://northskysupply.com/products/nss0000024), [anaquel](https://www.lockersmex.com.mx/Anaqueles) y [cartón](https://www.fibrebox.org/what-is-corrugated). Sí vi directamente las referencias locales y los tres cuartos anteriores. [Criterio previo y demás fuentes](CRITERIO.md) · [Aprendizajes](RECETA_5.md).

Desde la raíz del estudio, [generar.py](generar.py) guarda cada repetición en una carpeta nueva y la compara con la entrega. Añade `--comprobar` para revisar sin escribir.

```powershell
python -I -B proyectos/02_trazo_natural/prueba_astra_bodega/generar.py
```
