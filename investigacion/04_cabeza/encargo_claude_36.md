# Encargo 36 (Claude Opus 5.5, xhigh, por CLI): corregir la sala y hacer la cocina

## Contexto

La sala del encargo 35 fue un salto grande. Lee la revisión del director en `proyectos/02_trazo_natural/prueba_claude_sala/REVISION_DIRECTOR.md`, la regla del estudio en `docs/COMO_DIBUJAMOS.md` (tiene reglas nuevas, 9 a 13) y `AGENTS.md`. Tu código de la sala está en `proyectos/02_trazo_natural/prueba_claude_sala/`; el de Astra que aprobó el usuario, en `proyectos/02_trazo_natural/prueba_astra_objetos/`.

## Parte 1: la sala, corregida (tope: 45 minutos)

Los cinco puntos de "Lo que todavía se ve falso": planta con cortes muy negros y puntitos, cobija que cae como lámina, cojines del respaldo casi iguales, cámara 2 que estira la tele, y portarretratos vacío. Mira las dos vistas antes de tocar nada, por si ves algo más.

Entrega `sala/sala_1.png`, `sala/sala_2.png` y `sala/antes_despues.png`.

## Parte 2: la cocina

De la misma casa. Cocina mexicana de todos los días, chica y usada:

1. **Estufa**, rehecha con la pluma nueva. La del encargo 34 tenía una tapa de vidrio que parecía tabla en blanco y un trapo con pliegues parejos.
2. **Mueble con tarja** (fregadero), llave y escurridor con trastes, y **alacena** arriba.
3. **Garrafón de agua** en su base.
4. **Refrigerador:** usa el de Astra tal cual (`refrigerador()` en `prueba_astra_objetos/comedor.py`; el usuario ya lo aprobó). Impórtalo o copia el código y dilo. Sirve para ver si los objetos de los dos conviven en el mismo cuarto.
5. Si sobra tiempo, una mesa chica con dos sillas (la silla puede ser la de Astra).
6. `cocina/cocina_1.png` y `cocina/cocina_2.png`: dos cámaras, 1920 × 1080, todo coincidiendo.

## A qué ponerle cuidado

- **Metal, loza y vidrio** son nuevos para ti: cada material con su propia curva y su propia línea. Que no se vea todo dibujado con la misma regla.
- **Cantos del mundo real:** lámina doblada, cubierta con grosor, puertas que no quedan perfectamente parejas.
- **Trastes:** pocos, reconocibles, apoyados de verdad.
- **Vida con causa:** qué se cocinó, quién lavó, qué quedó a medias. Pocas cosas y buenas. Cuida que el negro no se junte en las parrillas ni en el escurridor.
- El piso puede ser de loseta, pero no "demasiado perfecto".

## Cómo trabajar y límites

- `CRITERIO.md` **antes** de dibujar cada parte. En cada pasada mira la imagen completa y recortes ampliados, anota en `REVISION.md` y corrige. Mínimo tres pasadas para la estufa y la tarja, dos para lo demás.
- Escribe **solo** en `proyectos/02_trazo_natural/prueba_claude_casa/` (con `sala/` y `cocina/`). Copia ahí el código que necesites; lo demás solo se lee.
- No abras `prueba_astra_recamara/`, `prueba_astra_bano/`, `encargo_codex_33.md` ni `encargo_codex_37.md`: es lo que Astra hace al mismo tiempo.
- **Solo procesador**, sin Ollama, no más de 2 de los 4 núcleos. No instales paquetes, no hagas commits, no subas nada. Trabaja solo, sin otros agentes.
- No edites `RUN_ACTIVE.md`, `ENFOQUE.md`, `HUMAN_DECISIONS.md` ni la memoria.
- Referencias legales que solo se miran, con su URL. Solo línea, sin grises ni color, sin marcas ni personajes ni generadores de imágenes.
- Corre el código con `python -I ...` desde la raíz, sin `cd` y sin variables al inicio del comando. La hora se revisa con `python -I -c "import time;print(time.ctime())"`.
- Lleva un `AVANCE.md` de pocas líneas (qué está listo, qué falta); si se corta la cuota, te reanudan ahí.
- Tope: 3 horas de reloj en total.

## Entregables, en español sencillo

- Lo pedido en cada parte, una carpeta por mueble nuevo con 3 vistas de 1600 px o más, y `antes_despues_estufa.png` (catálogo, encargo 34 y ahora, **con el mismo ángulo**).
- `generar.py` con su comando, y los modelos separados de la escena.
- `RESULTADO.md`, una página: qué se hizo, qué sigue sin convencer, fuentes y comprobaciones (APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA). Si convence o no, lo decide el usuario.
