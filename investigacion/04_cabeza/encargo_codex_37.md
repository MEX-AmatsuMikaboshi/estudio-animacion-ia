# Encargo 37 (GPT-6.3 Astra, xhigh): el baño

## Contexto

Es el siguiente cuarto de la casa, con la regla del estudio (`docs/COMO_DIBUJAMOS.md`, léela completa). Lee también `AGENTS.md` y tu trabajo anterior: `proyectos/02_trazo_natural/prueba_astra_objetos/` y `proyectos/02_trazo_natural/prueba_astra_recamara/`. La recámara y el baño son de la misma casa mexicana y de la misma gente.

Este cuarto sirve para probar materiales que todavía no hemos dibujado: **porcelana, azulejo, metal, espejo y tela mojada**. Todo en línea, sin grises ni color.

## Qué entregar

1. **Excusado** (no está en el catálogo).
2. **Lavabo** (el actual está en `catalogo_objetos/lavabo/`; haz antes y después), con su llave, espejo y las cosas de quien lo usa.
3. **Regadera**: la zona de baño con su cortina o cancel, la salida de agua y las llaves.
4. **Toalla colgada**, con peso de tela usada.
5. `bano_1.png` y `bano_2.png`: el cuarto completo desde dos cámaras, 1920 × 1080. Todo debe coincidir entre las dos.

## A qué ponerle cuidado

- **Porcelana:** curvas continuas y pocas líneas. Es fácil que parezca plástico inflado o una caja redondeada.
- **Azulejo:** el usuario criticó un piso "demasiado perfecto". Aquí sí va azulejo, pero puesto por un albañil: decide dónde se dibuja la junta y dónde descansa la vista.
- **Espejo:** si lo que refleja confunde, quítalo. Si hay que explicar qué es, está mal dibujado.
- **Que viva alguien ahí:** pocas huellas, cada una con su causa.
- Baño chico y real: cuida que quepan las cosas y que se pueda caminar.

## Cómo trabajar y límites

- Como siempre: referencias legales que solo se miran (con URL), `CRITERIO.md` antes de dibujar, mirar a tamaño completo y en recortes, anotar lo falso en `REVISION.md` y corregir al menos dos veces.
- Escribe **solo** en `proyectos/02_trazo_natural/prueba_astra_bano/` (créala). Puedes copiar ahí tu pluma y tu código. Lo demás solo se lee.
- No abras las carpetas `prueba_claude_*` ni los archivos `encargo_claude_*.md`.
- **Solo procesador**: `CUDA_VISIBLE_DEVICES=-1`, sin Ollama, no más de 2 de los 4 núcleos.
- No instales paquetes, no hagas commits, no subas nada, no crees cuentas. Sin marcas ni personajes ni generadores de imágenes.
- Lleva un `AVANCE.md` de pocas líneas; si se corta la cuota, te reanudan ahí.
- Tope orientativo: 2 horas. Si recortas, recorta la toalla y dilo.

## Entregables, en español sencillo

- Las dos vistas del cuarto, una carpeta por mueble con 3 ángulos (mínimo 1600 px) y `antes_despues_lavabo.png`.
- `generar.py` con su comando y los modelos separados de la escena.
- `RESULTADO.md`, una página: qué se hizo, qué sigue sin convencer, fuentes y comprobaciones (APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA). Si convence o no, lo decide el usuario.
- `RECETA_3.md`, en pocas líneas, si aprendiste algo que sirva para otros cuartos.
