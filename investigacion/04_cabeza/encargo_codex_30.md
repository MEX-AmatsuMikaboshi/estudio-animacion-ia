# Encargo para Codex 30: segunda búsqueda de la forma 3, "cajas con cantos"

## Contexto

Lee `investigacion/17_referencias_anime/forma3_cajas/REVISION_CLAUDE.md` y `investigacion/17_referencias_anime/derechos_y_metodo.md`.

La primera búsqueda (encargo 29) dejó solo 5 referencias de profesionales. Los 9 modelos de Kenney se descartan por chicos.

Ahora buscamos dibujos **de profesionales**, de preferencia **con línea** y vistos **de esquina (3/4)**, para estos objetos:
- ropero, cómoda, refrigerador, microondas, caja de cartón, alacena, buró, televisión, mueble de televisión, lavadora y librero.
- Lo que más falta: refrigerador, buró, mueble de televisión y librero.

## Qué hacer, en este orden

1. **Ghibli que ya tenemos.** Revisa `investigacion/17_referencias_anime/indice_por_areas.csv` y `observaciones_visuales.txt`, y busca las filas de cocina, comedor, recámara, sala, tienda y escuela. Abre las imágenes candidatas en `investigacion/17_referencias_anime/ghibli/` y quédate con las que muestran uno de esos objetos **entero o casi entero, con sus cantos visibles y de buen tamaño** (que el objeto mida al menos 200 px). Meta: de 10 a 20.
2. **Mueblistas de dominio público.** Busca dibujos o diseños de muebles con licencia **CC0 o dominio público** en The Met (Open Access), Cooper Hewitt, el Rijksmuseum o Wikimedia Commons. De preferencia en 3/4 y con línea. Meta: de 6 a 12.
3. **Pepper&Carrot (David Revoy, CC BY 4.0).** Busca fondos o bocetos con muebles tipo caja. Meta: de 0 a 6.

## Reglas

- Escribe **solo** en `investigacion/17_referencias_anime/forma3_cajas/segunda/` (créala). Las descargas van a `segunda/libres/`. **No modifiques** nada fuera de esa carpeta: ni los CSV, ni el índice, ni lo del encargo 29.
- **Abre cada imagen que elijas** y describe solo lo que veas. Lo dudoso va como [SIN VERIFICAR].
- Ninguna imagen de menos de 400 px en su lado mayor, salvo que el objeto en sí mida 200 px o más.
- Nada de personajes ni caras. Nada hecho con IA. Nada de sitios piratas ni de servicios con candado.
- No uses Ollama, la visión local ni la GPU. No instales paquetes, no crees cuentas y no pagues nada. Máximo 150 MB de descargas.
- Ids:
  - las de Ghibli conservan su G####;
  - las nuevas siguen la numeración L#### después de L0041 (empiezan en L0042).

## Entregables (en español sencillo)

- `segunda/seleccion.csv`: id, archivo, objeto, vista, cantos_visibles, acabado (con línea / pintado / render), autor, es_profesional (sí/no y por qué), licencia, url, tamaño_objeto_px, motivo.
- `segunda/resumen.md` (máximo 30 líneas): cuántas buenas hay por objeto, sumando las 15 útiles de la primera búsqueda; las 3 mejores para empezar; qué objetos siguen sin referencia profesional.
- `segunda/licencias.md` y `segunda/hoja_contacto.png`, con su id.
