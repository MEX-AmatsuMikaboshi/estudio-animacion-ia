# Encargo 39 (GPT-6.3 Astra, xhigh): la lavandería

## Contexto

Es el siguiente cuarto de la casa, con la regla del estudio (`docs/COMO_DIBUJAMOS.md`, léela completa). Lee también `AGENTS.md`, tus trabajos en `proyectos/02_trazo_natural/prueba_astra_recamara/` y `prueba_astra_bano/`, y el `REVISION_DIRECTOR.md` de cada uno. Es la misma casa mexicana y la misma gente.

Este cuarto prueba lo que falta: **ropa colgada al aire, concreto, lámina y plástico**. Todo en línea, sin grises ni color.

## Qué entregar, en este orden

1. **Tendedero con ropa**: es lo principal. Prendas que se reconozcan por su corte y su tela (por ejemplo camisa, pantalón de mezclilla, calcetines, sábana), colgadas de la cuerda con pinzas. La cuerda se vence con el peso.
2. **Lavadero de concreto** con su pileta y la parte de tallar.
3. **Lavadora** (la actual está en `catalogo_objetos/lavadora_frontal/`; haz antes y después). Decide si es de carga frontal o superior según la casa, y dilo.
4. **Cubeta, escoba y canasta de ropa.** Pocas cosas y bien dibujadas.
5. `lavanderia_1.png` y `lavanderia_2.png`: el cuarto completo desde dos cámaras, 1920 × 1080. Todo debe coincidir entre las dos.

## A qué ponerle cuidado

- **La ropa no son trapos rectangulares.** Cada tela cae distinto: la mezclilla hace pocos dobleces y duros; la camisa, muchos y suaves; la sábana pesa al centro. El doblez nace de la pinza.
- **Nada de ondas repetidas.** En el baño la orilla de la cortina hizo la misma curva cinco veces y la cenefa repitió la misma flor.
- **Concreto:** se tiene que distinguir de la porcelana por su grueso y sus orillas gastadas, no por llenarlo de puntitos.
- **Líneas que chocan:** revisa que ninguna cuerda, tubo u orilla corra encima de otra. En el baño pasó con el tubo de la cortina y la moldura.
- **Líneas sueltas:** una junta o grieta que no toca nada parece una raya perdida. Si no explica algo, quítala.
- Debe caber una persona lavando, y el agua y el desagüe tienen que llegar a algún lado.

## Cómo trabajar y límites

- Como siempre: referencias legales que solo se miran (con URL), `CRITERIO.md` antes de dibujar, mirar a tamaño completo y en recortes, anotar lo falso en `REVISION.md` y corregir al menos dos veces.
- Escribe **solo** en `proyectos/02_trazo_natural/prueba_astra_lavanderia/` (ya existe). Puedes copiar ahí tu pluma y tu código. Lo demás solo se lee.
- No abras las carpetas `prueba_claude_*` ni los archivos `encargo_claude_*.md`.
- **Solo procesador**: `CUDA_VISIBLE_DEVICES=-1`, sin Ollama, no más de 2 de los 4 núcleos.
- No instales paquetes, no hagas commits, no subas nada, no crees cuentas. Sin marcas ni personajes ni generadores de imágenes.
- Lleva un `AVANCE.md` de pocas líneas y actualízalo al cerrar cada pieza; si se corta la cuota, te reanudan ahí.
- Tope orientativo: 2 horas. Si recortas, recorta la canasta y la escoba y dilo.

## Entregables, en español sencillo

- Las dos vistas del cuarto, una carpeta por pieza con 3 ángulos (mínimo 1600 px) y `antes_despues_lavadora.png`.
- `generar.py` con su comando y los modelos separados de la escena.
- `RESULTADO.md`, una página: qué se hizo, qué sigue sin convencer, fuentes y comprobaciones (APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA). Si convence o no, lo decide el usuario.
- `RECETA_4.md`, en pocas líneas, si aprendiste algo que sirva para otros cuartos.
