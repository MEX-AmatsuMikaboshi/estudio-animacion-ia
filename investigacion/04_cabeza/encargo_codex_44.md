# Encargo 44 (GPT-6.3 Astra, xhigh): las cosas de la cocina que faltan

## Contexto

La casa ya tiene sus nueve lugares. El usuario quiere ahora **un buen catálogo de objetos** antes de pasar a los animales (H-022 en `HUMAN_DECISIONS.md`). Lo que más falta son las cosas chicas de la cocina.

Lee `AGENTS.md`, `docs/COMO_DIBUJAMOS.md` completo y el `REVISION_DIRECTOR.md` de `prueba_astra_bodega/`, `prueba_astra_comedor/` y `prueba_astra_patio/`. El nivel que se busca es el de la bicicleta de la bodega y la manguera del patio. Es la misma casa mexicana y la misma gente.

## Qué entregar, en este orden

1. **Licuadora**: vaso transparente con su tapa, aspas que se alcanzan a ver, base con perilla y cable.
2. **Tabla de picar con cuchillo** y algo a medio picar (por ejemplo, cebolla o jitomate).
3. **Sartén** con uso, mango atornillado.
4. **Olla de peltre o aluminio con tapa**: asas remachadas, algún golpe en la orilla.
5. **Microondas** con la puerta entreabierta: se ve el plato de adentro.
6. **Plancha sobre su burro**, con el cable y una prenda a medio planchar.
7. `cocinando_1.png` y `cocinando_2.png`, 1920 × 1080: los objetos 1 a 5 sobre una barra o mesa, a media preparación, desde dos cámaras. Es un acercamiento a la barra, no un cuarto entero. Que se entienda qué se está cocinando y que alguien acaba de apartarse.

## A qué ponerle cuidado

- **Esta vez los objetos dan la vuelta completa.** Van a un catálogo con 16 vistas (8 giros por 2 alturas) y un video girando. Modela también atrás y abajo; nada de piezas pensadas solo para la cámara de frente. Revisa tú mismo cada objeto a 0°, 90°, 180° y 270° y desde 38° de altura.
- **Que la línea no brinque al girar.** En los muebles ya se midieron brincos de tinta entre cuadros seguidos. En dos de tus objetos dibuja 12 cuadros con 5° de giro cada uno, míralos seguidos y corrige las líneas de adentro que aparezcan o desaparezcan de golpe.
- **Objeto chico, detalle justo.** A 480 px se reconoce por su silueta. Un acercamiento premia el detalle, pero no se llena de rayitas.
- **Cada material se nota sin sombras**: el vidrio deja ver lo de atrás, el metal tiene pocos brillos largos, el plástico tiene cantos suaves, la comida es irregular.
- **Transparencias**: las cosas de atrás del vidrio se dibujan enteras (regla 18).
- **Quiebres:** los cables y las telas se doblan en curva, nunca en pico. En el patio la manguera quebró en un punto.
- **La cámara no se abre de más** (regla 12); falló en el patio y en otros cuartos. Las superficies grandes no se quedan vacías ni se llenan de marcas sueltas.

## Cómo trabajar y límites

- Como siempre: referencias legales que solo se miran (con URL), `CRITERIO.md` antes de dibujar, mirar a tamaño completo, en recortes y a 480 px, anotar lo falso en `REVISION.md` y corregir al menos dos veces.
- Escribe **solo** en `proyectos/02_trazo_natural/prueba_astra_cocina/` (ya existe). Puedes copiar ahí tu pluma y tu código. Lo demás solo se lee.
- No abras las carpetas `prueba_claude_*` ni los archivos `encargo_claude_*.md`. En `catalogo_casa/` trabaja otro agente: puedes leer `objetos.json`, nada más.
- Un módulo por objeto, con `modelo()` sin argumentos y `VISTAS`, como en la bodega: así el catálogo lo carga sin cambios. El frente mira igual que en tus cuartos anteriores.
- **Solo procesador**: `CUDA_VISIBLE_DEVICES=-1`, sin Ollama, no más de 2 de los 4 núcleos.
- No instales paquetes, no hagas commits, no subas nada, no crees cuentas. Sin marcas ni personajes ni generadores de imágenes.
- Lleva un `AVANCE.md` de pocas líneas y actualízalo al cerrar cada pieza. Si se corta la cuota, te reanudan ahí.
- Tope orientativo: 2 horas. Si recortas, recorta el punto 6 y dilo.

## Entregables, en español sencillo

- Una carpeta por objeto con 3 ángulos (mínimo 1600 px) y las dos vistas de la barra.
- `generar.py` con su comando y los modelos separados de la escena.
- `RESULTADO.md`, una página: qué se hizo, qué sigue sin convencer, fuentes y comprobaciones (APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA). Si convence o no, lo decide el usuario.
- `RECETA_8.md`, en pocas líneas, si aprendiste algo sobre objetos que giran.
