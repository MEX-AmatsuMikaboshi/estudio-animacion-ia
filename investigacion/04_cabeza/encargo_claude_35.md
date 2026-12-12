# Encargo 35 (Claude Opus 5.5, xhigh, por CLI): la sala, segunda vuelta

## Contexto

En el encargo 34 hiciste sofá, mesa de centro, mesa de comedor y estufa sin ver el trabajo de Astra. El director comparó los dos: el tuyo mejora el catálogo, pero **queda por debajo**. Lee la revisión en `proyectos/02_trazo_natural/prueba_claude_objetos/REVISION_DIRECTOR.md`.

Ahora sí puedes aprender de Astra. El usuario dijo de su trabajo "es un cambio abismal" y lo volvió la regla del estudio. Lee `docs/COMO_DIBUJAMOS.md`, toda la carpeta `proyectos/02_trazo_natural/prueba_astra_objetos/` (código, `CRITERIO.md`, `RECETA.md`, `REVISION.md`) y **mira sus imágenes a tamaño completo** junto a las tuyas antes de escribir nada.

## Qué entregar

La **sala completa**, al nivel de la recámara de Astra o mejor, para una casa mexicana donde vive gente:

1. **Sofá y mesa de centro**, rehechos.
2. **Mueble de televisión con televisión**, nuevo.
3. **Un librero o una planta grande**, lo que más le sirva al cuarto.
4. `sala_1.png` y `sala_2.png`: el mismo cuarto desde dos cámaras, 1920 × 1080, todo coincidiendo entre las dos.

La mesa de comedor y la estufa se quedan como están.

## Lo que hay que resolver

- **Líneas cortadas en guiones** en cojines y contactos. Es lo primero que delata a la computadora. Cero, en cualquier vista.
- **Cojines como paneles.** Que pesen: relleno que cede, tela que sobra, puntas que caen, asiento hundido que se note de frente.
- **Patas que se desvanecen** sobre el tapete en `sala.png`.
- **Cuarto vacío y genérico.** Que cada cosa cuente algo de quien vive ahí, con su causa. Pocas y buenas.

El usuario también criticó esto de la recámara de Astra; no lo repitas:
- tras la ventana había algo que no se entendía: si hay que explicarlo, está mal dibujado;
- el amarre de la cortina parecía un bloque duro;
- el piso era "demasiado perfecto", como de baño;
- unas rayas negras de apoyo junto a las patas se confundían con desgaste.

## Cómo trabajar

- Puedes copiar `tinta.py` de Astra a tu carpeta y partir de ella; es la pluma del estudio y así los cuartos se verán de la misma casa. Los modelos son tuyos. No copies sus muebles.
- Escribe `CRITERIO.md` **antes** de dibujar.
- Cada pasada: mira la imagen completa **y recortes ampliados** de contactos, telas y esquinas. Anota lo falso en `REVISION.md` y corrígelo. Mínimo tres pasadas para el sofá y dos para lo demás. **Si en tu informe vas a escribir que algo sigue fallando y se puede arreglar, arréglalo antes.**
- Compara cada pasada contra `prueba_astra_objetos/recamara.png` y pregúntate cuál de las dos parece hecha por una persona, y por qué.

## Límites

- Escribe **solo** en `proyectos/02_trazo_natural/prueba_claude_sala/` (créala). Lo demás solo se lee. No abras `prueba_astra_recamara/` ni el encargo 33: es lo que Astra hace al mismo tiempo.
- **Solo procesador**, sin Ollama, no más de la mitad de los núcleos. No instales paquetes, no hagas commits, no subas nada.
- Tú mismo miras tus dibujos con Read. Trabaja solo, sin otros agentes. No edites `RUN_ACTIVE.md`, `ENFOQUE.md`, `HUMAN_DECISIONS.md` ni la memoria.
- Referencias legales que solo se miran, con su URL. Solo línea, sin grises ni color, sin marcas ni personajes ni generadores de imágenes.
- Corre el código con `python -I ...` desde la raíz, sin `cd` y sin variables al inicio del comando.
- Tope: 2 horas de reloj. Revisa la hora con `python -I -c "import time;print(time.ctime())"`; no la calcules a ojo.

## Entregables, en español sencillo

- `sala_1.png`, `sala_2.png` y `comparacion_sofa.png` (catálogo, encargo 34 y ahora).
- Una carpeta por mueble con 3 vistas de 1600 px o más y sus versiones.
- `generar.py` con su comando, y los modelos separados de la escena.
- `CRITERIO.md`, `REVISION.md` y `RESULTADO.md` (una página: qué aprendiste de Astra, qué sigue sin convencer, fuentes y comprobaciones con APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA). Si convence o no, lo decide el usuario.
