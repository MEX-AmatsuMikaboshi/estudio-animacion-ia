# Encargo 33 (GPT-6.3 Astra, xhigh): terminar la recámara

## Contexto

Al usuario le gustaron mucho tus cuatro muebles (encargo 32): "es un cambio abismal". Esa forma de trabajar ya es la regla del estudio: `docs/COMO_DIBUJAMOS.md`. Ahora quiere que sigas. Lee también `proyectos/02_trazo_natural/prueba_astra_objetos/` completo (es tu trabajo anterior) y `AGENTS.md`.

Se te acabó la cuota antes de escribir `RESULTADO.md`; lo escribió Claude. **Esta vez guarda avances presentables desde temprano** y escribe el informe antes de las comprobaciones finales. Lleva un `AVANCE.md` de pocas líneas (qué está listo, qué falta, qué ibas a hacer): si se corta la cuota, te van a reanudar ahí mismo. `docs/COMO_DIBUJAMOS.md` tiene reglas nuevas (9 a 13); léelas.

## Parte 1: corregir lo que no convenció en `recamara.png`

Dicho por el usuario:
1. **La ventana.** No entendió qué era: "¿una ventana, una alacena?", "veo como un frasco de algo en una repisa y no sé si es un reflejo". Es el tinaco. Que a la primera se lea "ventana". Si lo de afuera no se entiende solo, quítalo.
2. **La cortina.** El amarre parece un bloque duro y la orilla de abajo se ve rota.
3. **Una almohada está demasiado abombada.** Él cree que es la derecha; en el dibujo la más levantada es la izquierda. Revisa las dos: peso y hundimiento creíbles.
4. **El piso** parece de baño y está "demasiado perfecto". Que sea piso de recámara de una casa mexicana y que se sienta vivido, sin llenarlo de rayas.
5. **Las rayas negras junto a las patas del buró.** No supo si eran desgaste. Eran tu marca de apoyo. Resuelve el contacto con el piso de una forma que no haya que explicar, o quítalas.

Visto por Claude:
6. La esquina izquierda de la cobija termina en un pico con escalón.
7. La línea sigue muy pareja entre objetos. Que la madera, la tela, el vidrio y el barro no se sientan dibujados con la misma regla.
8. Los lentes se enredan visualmente en algunas vistas.

## Parte 2: completar el cuarto

Agrega, con el mismo nivel y como modelos reutilizables:
- **un ropero** (el actual está en `catalogo_objetos/ropero/`; haz comparación de antes y después);
- **una cómoda con espejo**;
- dos o tres cosas chicas de alguien que vive ahí, con una causa clara para estar donde están.

Cada mueble nuevo, en 3 ángulos. Luego, el cuarto completo en **dos cámaras** distintas, 1920 × 1080: la de antes corregida y otra que muestre el ropero y la cómoda. Es el mismo cuarto: todo debe coincidir entre las dos.

## Cómo trabajar

Como en `docs/COMO_DIBUJAMOS.md`: referencias, criterio escrito, dibujar, mirar a tamaño completo, anotar lo falso y corregir al menos dos veces. Referencias legales que solo se miran, con su URL. Solo línea, sin grises ni color, sin marcas ni personajes.

## Límites

- Escribe **solo** en `proyectos/02_trazo_natural/prueba_astra_recamara/` (créala). Puedes copiar ahí tu código anterior; la carpeta anterior y el catálogo no se modifican.
- No abras las carpetas `proyectos/02_trazo_natural/prueba_claude_*` ni los archivos `investigacion/04_cabeza/encargo_claude_*.md`: son el trabajo de otro agente con el que se te va a comparar.
- **Solo procesador**: `CUDA_VISIBLE_DEVICES=-1`, sin Ollama, no más de 2 de los 4 núcleos: otro agente trabaja al mismo tiempo.
- No instales paquetes, no hagas commits, no subas nada, no crees cuentas.
- Tope orientativo: 2 horas. Primero la parte 1; si recortas, recorta la 2 y dilo.

## Entregables, en español sencillo

- `recamara_1.png` y `recamara_2.png`; `antes_despues_recamara.png` con la anterior y la corregida.
- Una carpeta por mueble nuevo con sus 3 vistas (mínimo 1600 px).
- `generar.py` con el comando para repetirlo, y los modelos separados de la escena.
- `RESULTADO.md`, una página: respuesta a cada uno de los 8 puntos, qué sigue sin convencer, fuentes y comprobaciones (APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA). Si convence o no, lo decide el usuario.
- Si aprendiste una regla nueva que sirva para otros cuartos, agrégala en `RECETA_2.md`, en pocas líneas.
