# Encargo para Codex 29: dibujos legales de la forma 3, "cajas con cantos"

## Contexto

Lee `ENFOQUE.md` (paso 1) y `investigacion/17_referencias_anime/derechos_y_metodo.md`. El estudio aprende cómo dibujan los profesionales cada forma básica. Ahora toca la **forma 3: cajas con cantos** (ropero, cómoda, refrigerador, microondas, cajas de cartón, alacenas, buró, televisión y su mueble, lavadora, librero). Necesitamos de 2 a 3 buenos dibujos por objeto para luego reconstruirlos en 3D.

## Qué hacer

1. **Buscar en lo que ya tenemos.** En `investigacion/17_referencias_anime/indice_por_areas.csv` (y `observaciones_visuales.txt`) busca filas con objetos de esa forma. Abre cada imagen candidata y quédate con las que de verdad muestran el objeto **entero o casi entero, con sus cantos visibles**. Prefiere las de "con línea visible".
2. **Buscar material libre nuevo**, solo si lo de arriba da menos de 12 buenas: dibujos de muebles o cajas con licencia **CC0 o CC BY** (OpenGameArt, Wikimedia Commons, Blender Studio, Pepper&Carrot de David Revoy). Nada sin licencia clara, nada hecho con IA, nada de sitios piratas ni de servicios con candado.
3. Para cada imagen elegida anota: id (las de Ghibli ya lo tienen, G####; las nuevas siguen la numeración L#### de `fuentes_libres.csv`), objeto, vista aproximada (de frente, 3/4, desde arriba), qué cantos se ven, si tiene línea o va pintado, y por qué sirve.

## Reglas

- Escribe **solo** en `investigacion/17_referencias_anime/forma3_cajas/` (créala). Las descargas nuevas van a `forma3_cajas/libres/`. **No modifiques** los CSV, el índice ni nada fuera de esa carpeta.
- No uses Ollama, la visión local ni la GPU. Mira las imágenes tú mismo.
- No instales paquetes, no crees cuentas, no pagues nada. Máximo 100 MB de descargas.
- No inventes datos ni describas imágenes que no hayas abierto. Lo dudoso va como [SIN VERIFICAR].
- Nada de personajes ni caras: solo objetos.

## Entregables (español sencillo)

- `seleccion.csv`: id, archivo, objeto, vista, cantos_visibles, acabado, licencia, url, motivo.
- `resumen.md` (máximo 30 líneas): cuántas buenas hay por objeto, las 3 mejores para empezar y qué objetos se quedaron sin referencia.
- `licencias.md` si bajaste algo nuevo.
- `hoja_contacto.png` con las elegidas y su id.
