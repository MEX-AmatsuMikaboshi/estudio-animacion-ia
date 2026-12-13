# Encargo 40 (GPT-6.3 Astra, xhigh): la bodega

## Contexto

Es el siguiente cuarto de la casa, con la regla del estudio (`docs/COMO_DIBUJAMOS.md`, léela completa). Lee también `AGENTS.md`, tus trabajos en `proyectos/02_trazo_natural/prueba_astra_recamara/`, `prueba_astra_bano/` y `prueba_astra_lavanderia/`, y el `REVISION_DIRECTOR.md` de cada uno. Es la misma casa mexicana y la misma gente.

Este cuarto prueba lo que falta: **mecanismos de metal, cartón y un lugar lleno de cosas que aun así se entienda**. Todo en línea, sin grises ni color.

## Qué entregar, en este orden

1. **Bicicleta** usada, recargada en la pared. Es lo principal y lo más difícil: cuadro, horquilla, cadena, pedales, frenos, rayos. No está en el catálogo.
2. **Escalera de tijera** plegada o abierta, la que convenga al cuarto.
3. **Caja de herramientas** abierta, con pocas herramientas que se reconozcan.
4. **Anaquel de metal con cajas de cartón** (los actuales están en `catalogo_objetos/anaquel_metal/` y `catalogo_objetos/caja_carton/`; haz antes y después).
5. `bodega_1.png` y `bodega_2.png`: el cuarto completo desde dos cámaras, 1920 × 1080. Todo debe coincidir entre las dos.

## A qué ponerle cuidado

- **La bicicleta tiene que funcionar.** La cadena une el plato con la estrella de atrás, los pedales quedan opuestos, el manubrio gira con la horquilla y las llantas tocan el piso. Quien ande en bici no debe encontrarle un error.
- **Rayos y cadena sin mancha negra** (regla 10). Decide cuántos se dibujan y con qué grueso según el tamaño al que se ve.
- **Cartón:** orillas que ceden, tapas que no cierran parejo, cinta. Cada caja con su historia: no clones.
- **Lleno pero claro.** Primero se lee la bicicleta, luego el anaquel y al final lo demás. Revisa la lectura con la imagen reducida a 480 px de ancho.
- **Que se note quién vive ahí:** lo que una familia guarda, sin letreros y sin que haya que explicarlo. La lavandería quedó algo vacía de eso.
- **Piso de cemento, no cuadrícula.** En la lavandería el piso volvió a salir demasiado perfecto.
- Los dobleces y las costuras se siguen: una línea no cruza por encima de otra de la misma tela.

## Cómo trabajar y límites

- Como siempre: referencias legales que solo se miran (con URL), `CRITERIO.md` antes de dibujar, mirar a tamaño completo y en recortes, anotar lo falso en `REVISION.md` y corregir al menos dos veces.
- Escribe **solo** en `proyectos/02_trazo_natural/prueba_astra_bodega/` (ya existe). Puedes copiar ahí tu pluma y tu código. Lo demás solo se lee.
- No abras las carpetas `prueba_claude_*` ni los archivos `encargo_claude_*.md`.
- **Solo procesador**: `CUDA_VISIBLE_DEVICES=-1`, sin Ollama, no más de 2 de los 4 núcleos.
- No instales paquetes, no hagas commits, no subas nada, no crees cuentas. Sin marcas ni personajes ni generadores de imágenes.
- Lleva un `AVANCE.md` de pocas líneas y actualízalo al cerrar cada pieza; si se corta la cuota, te reanudan ahí.
- Tope orientativo: 2 horas. Si recortas, recorta la escalera y dilo.

## Entregables, en español sencillo

- Las dos vistas del cuarto, una carpeta por pieza con 3 ángulos (mínimo 1600 px) y `antes_despues_anaquel.png`.
- `generar.py` con su comando y los modelos separados de la escena.
- `RESULTADO.md`, una página: qué se hizo, qué sigue sin convencer, fuentes y comprobaciones (APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA). Si convence o no, lo decide el usuario.
- `RECETA_5.md`, en pocas líneas, si aprendiste algo que sirva para otros cuartos.
