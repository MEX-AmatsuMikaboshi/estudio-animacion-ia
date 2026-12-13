# Encargo 42 (GPT-6.3 Astra, xhigh): la entrada y el patio

## Contexto

Es el último lugar de la casa, con la regla del estudio (`docs/COMO_DIBUJAMOS.md`, léela completa: hay reglas nuevas, de la 14 a la 19). Lee también `AGENTS.md`, tus cuartos anteriores en `proyectos/02_trazo_natural/` y el `REVISION_DIRECTOR.md` de cada uno, sobre todo `prueba_astra_bodega/` (el mejor, ese es el nivel) y `prueba_astra_comedor/` (el último). Es la misma casa mexicana y la misma gente.

Es la primera vez que salimos: **pared por fuera, plantas, piso de exterior y cielo abierto**. Todo en línea, sin grises ni color.

## Qué entregar, en este orden

1. **La puerta de la casa** por fuera, con su marco, chapa, bisagras y escalón, entreabierta. Antes y después con `puerta` del catálogo (`catalogo_objetos/`).
2. **Macetas con plantas**: tres plantas distintas en recipientes distintos (una puede ser una cubeta o lata reusada, sin marca).
3. **La manguera** conectada a su llave de agua: enrollada como la dejó alguien, no en círculos perfectos.
4. **Mesita de patio con una silla o banco**, para sentarse afuera. Parte de `mesa_terraza` del catálogo.
5. **Tapete de entrada y bote de basura** (hay `bote_basura` en el catálogo).
6. `patio_1.png` y `patio_2.png`: el mismo patio desde dos cámaras, 1920 × 1080. Una mira hacia la puerta de la casa; la otra, desde cerca de la puerta hacia el patio. Todo debe coincidir entre las dos.

## A qué ponerle cuidado

- **Las plantas** son lo más difícil. Cada una se reconoce por cómo crece: de dónde sale el tallo, cómo pesa la hoja, cuál tapa a cuál. Ni hojas de papel con picos ni una mancha negra (regla 10). Pocas hojas bien puestas valen más que muchas. Las de la ventana del comedor parecían recortes.
- **La pared y el piso de afuera** se entienden con poca línea: una orilla gastada, una junta, un pedazo donde se ve el material. No llenes de ladrillitos ni de grietas sueltas, y no hagas cuadrícula.
- **La manguera** es un solo tubo del mismo grueso: se puede seguir con el dedo de la llave a la punta, se encima sobre sí misma y descansa en el piso.
- **Que se sienta vivido.** Al comedor le faltó. Dos o tres cosas que cuenten quién vive ahí y qué estaba haciendo, sin letreros.
- **Si hay que explicar qué es, sobra** (regla 7). No pongas tinaco: al usuario no le gustó. Si un objeto visto de frente se confunde, gíralo.
- Nada de cortinas al viento, puntas sueltas bajo otra pieza ni dos cosas iguales con la misma marca.
- Se puede entrar a la casa, llegar a la llave y sentarse (regla 15).

## Cómo trabajar y límites

- Como siempre: referencias legales que solo se miran (con URL), `CRITERIO.md` antes de dibujar, mirar a tamaño completo, en recortes y a 480 px, anotar lo falso en `REVISION.md` y corregir al menos dos veces.
- Hay exteriores y una entrada de referencia en `investigacion/17_referencias_anime/libres/` (Spiral Atlas, CC BY 3.0). Solo se miran.
- Escribe **solo** en `proyectos/02_trazo_natural/prueba_astra_patio/` (ya existe). Puedes copiar ahí tu pluma y tu código. Lo demás solo se lee.
- No abras las carpetas `prueba_claude_*` ni los archivos `encargo_claude_*.md`.
- **Solo procesador**: `CUDA_VISIBLE_DEVICES=-1`, sin Ollama, no más de 2 de los 4 núcleos.
- No instales paquetes, no hagas commits, no subas nada, no crees cuentas. Sin marcas ni personajes ni generadores de imágenes.
- Lleva un `AVANCE.md` de pocas líneas y actualízalo al cerrar cada pieza. Si se corta la cuota, te reanudan ahí.
- Tope orientativo: 2 horas. Si recortas, recorta el punto 5 y dilo.

## Entregables, en español sencillo

- Las dos vistas del patio, una carpeta por pieza con 3 ángulos (mínimo 1600 px) y `antes_despues_puerta.png`.
- `generar.py` con su comando y los modelos separados de la escena.
- `RESULTADO.md`, una página: qué se hizo, qué sigue sin convencer, fuentes y comprobaciones (APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA). Si convence o no, lo decide el usuario.
- `RECETA_7.md`, en pocas líneas, si aprendiste algo que sirva para otros exteriores.
