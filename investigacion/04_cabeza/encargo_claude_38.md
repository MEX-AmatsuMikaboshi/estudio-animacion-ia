# Encargo 38 (Claude Opus 5.5, xhigh, por CLI): corregir la cocina y hacer el cuarto del hijo

## Contexto

Lee `docs/COMO_DIBUJAMOS.md`, `AGENTS.md` y las dos revisiones del director: `proyectos/02_trazo_natural/prueba_claude_casa/REVISION_DIRECTOR.md` (tu cocina) y `proyectos/02_trazo_natural/prueba_astra_recamara/REVISION_DIRECTOR.md` (la recámara de Astra, lo mejor hasta ahora).

**Antes de dibujar, abre a tamaño completo `prueba_astra_recamara/recamara_1.png` y `recamara_2.png`** y compáralas con tus `cocina_1.png` y `cocina_2.png`. Escribe en `CRITERIO.md` qué hace ella que tú no haces. Fíjate en la carpintería, en las curvas y en cómo reparte el detalle. Lee su código si te ayuda.

## Parte 1: la cocina, corregida (tope: 45 minutos)

Los seis puntos de "Lo que todavía se ve falso", empezando por el mantel y las rayas sueltas en el aire. Entrega `cocina/cocina_1.png`, `cocina/cocina_2.png` y `cocina/antes_despues.png`.

## Parte 2: el cuarto del hijo

De la misma casa, de un niño de primaria. Todo como modelos reutilizables:

1. **Cama individual** destendida por alguien que se levantó con prisa. La tela es donde más te falta: dale el mayor tiempo.
2. **Escritorio con silla**, con una tarea a medias. El cuaderno de la sala es de este niño.
3. **Mochila** (la actual está en `catalogo_objetos/mochila_lona/`; haz antes y después con el mismo ángulo).
4. **Balón** y **uno o dos juguetes**, con causa para estar donde están.
5. **Repisa o librero chico.**
6. `cuarto/cuarto_1.png` y `cuarto/cuarto_2.png`: dos cámaras, 1920 × 1080, todo coincidiendo.

Nada de personajes, ni en juguetes ni en carteles.

## Antes de dar algo por terminado

Busca a propósito estas fallas, que ya salieron tres veces:
- líneas cortadas en guiones o que terminan en el aire;
- curvas que se ven hechas de pedazos rectos, en siluetas y en elipses;
- cosas que solo se entienden con explicación: tápales el nombre y pregúntate qué son;
- superficies grandes vacías que se sienten sin terminar, o detalle repetido como sello.

## Cómo trabajar y límites

- `CRITERIO.md` antes de dibujar cada parte; `REVISION.md` con lo falso de cada pasada. Mínimo tres pasadas para la cama, dos para lo demás.
- Escribe **solo** en `proyectos/02_trazo_natural/prueba_claude_cuarto/` (con `cocina/` y `cuarto/`). Copia ahí el código que necesites; lo demás solo se lee.
- No abras `prueba_astra_bano/` ni `encargo_codex_37.md`: Astra trabaja ahí al mismo tiempo.
- **Solo procesador**, sin Ollama, no más de 2 de los 4 núcleos. No instales paquetes, no hagas commits, no subas nada. Trabaja solo, sin otros agentes.
- No edites `RUN_ACTIVE.md`, `ENFOQUE.md`, `HUMAN_DECISIONS.md` ni la memoria.
- Referencias legales que solo se miran, con su URL. Solo línea, sin grises ni color, sin marcas ni generadores de imágenes.
- Corre el código con `python -I ...` desde la raíz, sin `cd` y sin variables al inicio del comando. La hora se revisa con `python -I -c "import time;print(time.ctime())"`.
- Lleva un `AVANCE.md` de pocas líneas; si se corta la cuota, te reanudan ahí.
- Tope: 3 horas de reloj. Las veces pasadas acabaste en 40 minutos con fallas a la vista: **usa el tiempo en corregir.**

## Entregables, en español sencillo

- Lo pedido en cada parte y una carpeta por mueble nuevo con 3 vistas de 1600 px o más.
- `generar.py` con su comando, y los modelos separados de la escena.
- `RESULTADO.md`, una página: qué se hizo, qué sigue sin convencer, fuentes y comprobaciones (APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA). Si convence o no, lo decide el usuario.
