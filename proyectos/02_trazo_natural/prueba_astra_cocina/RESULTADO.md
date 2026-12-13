# Encargo 44 · Huevos rancheros a medio hacer

**[Barra de frente](cocinando_1.png) · [Barra desde arriba y a la izquierda](cocinando_2.png) · [Las seis piezas juntas](piezas.png)**

[DECISIÓN DE DISEÑO] Dos huevos en la sartén, tortillas sobre la servilleta y la salsa pendiente. Quedaron media cebolla en la tabla, jitomate partido, chiles, cáscaras y la puerta del microondas abierta. Las dos cámaras miran la misma barra de 1920 × 1080, sin mover nada entre tomas.

| Pieza | Dibujos grandes | Ocho giros por altura y base | Vuelta |
|---|---|---|---|
| Licuadora | [Frente](licuadora/01_frente.png) · [Costado](licuadora/02_costado.png) · [Desde arriba](licuadora/03_arriba.png) | [12°](vueltas/licuadora/tira_12.png) · [38°](vueltas/licuadora/tira_38.png) · [Debajo](vueltas/licuadora/debajo.png) | [Vídeo](vueltas/licuadora/vuelta.mp4) |
| Tabla y cuchillo | [Frente](tabla/01_frente.png) · [Costado](tabla/02_costado.png) · [Desde arriba](tabla/03_arriba.png) | [12°](vueltas/tabla/tira_12.png) · [38°](vueltas/tabla/tira_38.png) · [Debajo](vueltas/tabla/debajo.png) | [Vídeo](vueltas/tabla/vuelta.mp4) |
| Sartén | [Frente](sarten/01_frente.png) · [Costado](sarten/02_costado.png) · [Desde arriba](sarten/03_arriba.png) | [12°](vueltas/sarten/tira_12.png) · [38°](vueltas/sarten/tira_38.png) · [Debajo](vueltas/sarten/debajo.png) | [Vídeo](vueltas/sarten/vuelta.mp4) |
| Olla de aluminio | [Frente](olla/01_frente.png) · [Costado](olla/02_costado.png) · [Desde arriba](olla/03_arriba.png) | [12°](vueltas/olla/tira_12.png) · [38°](vueltas/olla/tira_38.png) · [Debajo](vueltas/olla/debajo.png) | [Vídeo](vueltas/olla/vuelta.mp4) |
| Microondas | [Frente](microondas/01_frente.png) · [Costado](microondas/02_costado.png) · [Desde arriba](microondas/03_arriba.png) | [12°](vueltas/microondas/tira_12.png) · [38°](vueltas/microondas/tira_38.png) · [Debajo](vueltas/microondas/debajo.png) | [Vídeo](vueltas/microondas/vuelta.mp4) |
| Plancha y burro | [Frente](plancha/01_frente.png) · [Costado](plancha/02_costado.png) · [Desde arriba](plancha/03_arriba.png) | [12°](vueltas/plancha/tira_12.png) · [38°](vueltas/plancha/tira_38.png) · [Debajo](vueltas/plancha/debajo.png) | [Vídeo](vueltas/plancha/vuelta.mp4) |

## Qué sigue sin convencerme

A 90° y poca altura, el [mango de la sartén](vueltas/sarten/h12_090.png) se ve de punta y las [patas del burro](vueltas/plancha/h12_090.png) se confunden. En la segunda toma se pierde el extremo de la servilleta. La decisión visual queda en tus manos.

## Comprobaciones y fuentes

- **APROBADA** la revisión de 18 dibujos de al menos 1600 px por lado, dos tomas, 96 vistas de giro, seis bases y [seis vídeos](proceso/cierre/videos.png). Hice dos rondas de correcciones por pieza. [Revisión y recortes](REVISION.md).
- **APROBADA** la prueba de [apoyos, cables y vidrio](camaras.json). El vaso conservó todos los trazos de atrás. En dos giros de 12 cuadros se redujeron los saltos de tinta. [Qué cambié](RECETA_8.md).
- **APROBADA** la repetición en un procesador lógico. Coincidieron los 196 archivos comparados. Los seis modelos se cargaron por separado. **NO EJECUTADA** la integración en el catálogo compartido, fuera del encargo.
- **BLOQUEADA** la vista directa de las fotografías externas. Consulté sus descripciones y vi las referencias locales, entre ellas el [microondas](https://commons.wikimedia.org/wiki/File:Microwave_oven.svg) y la [mesa de los huevos](https://www.ghibli.jp/gallery/kokurikozaka005.jpg). [Fuentes por pieza y criterios previos](CRITERIO.md).

Para repetir todo en otra carpeta, ejecutar desde la raíz del estudio

```powershell
python -I -B proyectos/02_trazo_natural/prueba_astra_cocina/generar.py --completo
```

Con `--comprobar` en lugar de `--completo` se revisan los originales sin escribir archivos.
