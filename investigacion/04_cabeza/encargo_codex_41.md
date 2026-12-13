# Encargo 41 (GPT-6.3 Astra, xhigh): el comedor

## Contexto

Es el siguiente cuarto de la casa, con la regla del estudio (`docs/COMO_DIBUJAMOS.md`, léela completa). Lee también `AGENTS.md`, tus cuartos anteriores en `proyectos/02_trazo_natural/` (`prueba_astra_recamara/`, `prueba_astra_bano/`, `prueba_astra_lavanderia/` y `prueba_astra_bodega/`) y el `REVISION_DIRECTOR.md` de cada uno. La bodega es lo mejor hasta ahora: ese es el nivel. Es la misma casa mexicana y la misma gente.

Este cuarto prueba lo que falta: **mantel puesto sobre una mesa, vidrio transparente y loza**. Todo en línea, sin grises ni color.

## Qué entregar, en este orden

1. **Mesa con mantel**, para una familia. El mantel es lo principal: cae por las orillas, se junta en las esquinas y se nota la mesa debajo.
2. **Sillas**: un solo modelo, cada una puesta distinta porque alguien la movió. Las actuales están en `catalogo_objetos/` (`silla`, `silla_barrotes`, `silla_respaldo_alto`); haz antes y después con la que corresponda. Si usas la silla de `prueba_astra_objetos/`, mejórala y dilo.
3. **Vitrina o trastero** con puertas de vidrio y loza adentro.
4. **Lo que quedó en la mesa** después de comer: pocas cosas, entre ellas una jarra de vidrio con agua y un frutero. Sin comida preparada.
5. `comedor_1.png` y `comedor_2.png`: el cuarto completo desde dos cámaras, 1920 × 1080. Todo debe coincidir entre las dos.

## A qué ponerle cuidado

- **El mantel no es una caja con rayas.** La tela que sobra en cada esquina tiene que ir a algún lado. Comprueba su medida (regla 14). El bordado o la raya de la orilla sigue el doblez; ninguna línea cruza por encima de otra de la misma tela.
- **Vidrio:** se reconoce por el borde, por su grueso y por lo que se ve atrás un poco movido. No por rayitas diagonales repetidas en todas partes.
- **Loza detrás del vidrio:** que se entienda sin volverse mancha negra.
- **Piezas iguales no son clones** (regla 11): sillas, platos, puertas. En la bodega las cajas traían la cinta casi en el mismo lugar.
- **Huellas de uso que se entiendan de cerca.** Los raspones de la bici parecían garabatos. Si no mejora el dibujo, quítala.
- **Piso con vida, sin cuadrícula perfecta.** Decide el material según la casa.
- Que se pueda sacar una silla y sentarse (regla 15).

## Cómo trabajar y límites

- Como siempre: referencias legales que solo se miran (con URL), `CRITERIO.md` antes de dibujar, mirar a tamaño completo, en recortes y a 480 px, anotar lo falso en `REVISION.md` y corregir al menos dos veces.
- Hay un comedor de referencia en `investigacion/17_referencias_anime/libres/` (Spiral Atlas, CC BY 3.0). Solo se mira.
- Escribe **solo** en `proyectos/02_trazo_natural/prueba_astra_comedor/` (ya existe). Puedes copiar ahí tu pluma y tu código. Lo demás solo se lee.
- No abras las carpetas `prueba_claude_*` ni los archivos `encargo_claude_*.md`.
- **Solo procesador**: `CUDA_VISIBLE_DEVICES=-1`, sin Ollama, no más de 2 de los 4 núcleos.
- No instales paquetes, no hagas commits, no subas nada, no crees cuentas. Sin marcas ni personajes ni generadores de imágenes.
- Lleva un `AVANCE.md` de pocas líneas y actualízalo al cerrar cada pieza. La cuota puede cortarse pronto: escribe primero `CRITERIO.md` y te reanudan ahí.
- Tope orientativo: 2 horas. Si recortas, recorta lo de la mesa y dilo.

## Entregables, en español sencillo

- Las dos vistas del cuarto, una carpeta por pieza con 3 ángulos (mínimo 1600 px) y `antes_despues_silla.png`.
- `generar.py` con su comando y los modelos separados de la escena.
- `RESULTADO.md`, una página: qué se hizo, qué sigue sin convencer, fuentes y comprobaciones (APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA). Si convence o no, lo decide el usuario.
- `RECETA_6.md`, en pocas líneas, si aprendiste algo que sirva para otros cuartos.
