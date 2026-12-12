# Encargo 34 (Claude Opus 5.5, xhigh, por CLI): cuatro objetos de la casa que convenzan

Son las mismas instrucciones que recibió GPT-6.3 Astra en el encargo 32, con otros objetos. El usuario va a comparar los dos trabajos.

## Contexto

El usuario pide: "intentar hacerlos mucho más realistas, sin llegar al realismo, porque se siguen viendo no convincentes". Antes ya había dicho que los objetos se ven "cuadrados" y "demasiado perfectos".

Mira `hoja_vistas.png` de `sofa`, `mesa_centro`, `mesa` y `estufa` en `proyectos/02_trazo_natural/catalogo_objetos/`. Diagnóstico del director, que puedes corregir:
- son cajas lisas con muy pocas partes: no se entiende cómo están armadas ni de qué son;
- el sofá son bloques apilados: los cojines no pesan ni se hunden;
- las mesas son una tabla con patas pegadas;
- la línea antigua tiembla al azar, y ese temblor no es naturalidad;
- todo está nuevo, alineado y sin nadie que lo use.

Lee `AGENTS.md`, las secciones de línea, materiales y peso de `VISION_DEL_ESTUDIO.md`, `catalogo_objetos/FORMATO.md`, `estudio_referencias/reconstruccion_v1/README.md` e `investigacion/14_trazo_natural/materiales_y_peso/`.

## Qué entregar

Versiones nuevas de **sofá, mesa de centro, mesa de comedor y estufa**, de una casa mexicana de hoy donde vive gente. Dibujo animado estilo anime, **solo línea**, sin color, sin grises de relleno y sin realismo fotográfico. Diseños propios, sin marcas ni personajes.

Cada objeto, desde **3 ángulos** útiles para una escena (altura de ojos en 3/4, otro 3/4 y uno desde arriba). Debe ser el mismo objeto en los tres, porque después se va a animar. Tú decides el método y puedes hacer modelos nuevos desde cero.

## Cómo trabajar

1. Por objeto, estudia 2 o 3 referencias reales o dibujos profesionales legales. Las de Ghibli que ya están en `investigacion/17_referencias_anime/` solo se miran: no se calcan, no se copian ni se incluyen en láminas. Anota fuente y URL.
2. Antes de dibujar, escribe en `CRITERIO.md`, por objeto: cómo está armado, qué partes lo hacen reconocible, qué hace el peso, dónde se nota el uso y qué líneas **no** se van a dibujar.
3. Más detalle no es más convincente. Detalle donde importa y descanso donde no. Que cada irregularidad tenga causa (peso, uso, material, armado), nunca ruido al azar.
4. Empieza por **el sofá y la mesa de centro**. Míralos a tamaño completo, anota lo que sigue viéndose falso y corrige al menos dos veces. Aplica lo aprendido a la mesa de comedor y a la estufa.
5. Compara siempre contra la versión actual, con el mismo ángulo y tamaño.
6. Al final, dibuja un rincón de sala con el sofá y la mesa de centro juntos, para ver si se sienten del mismo mundo.

## Límites

- Escribe **solo** en `proyectos/02_trazo_natural/prueba_claude_objetos/` (créala). El catálogo no se toca: sus objetos se cambian solo si el usuario aprueba.
- **Solo procesador**: `CUDA_VISIBLE_DEVICES=-1`, nada de Ollama y no más de la mitad de los núcleos.
- No instales paquetes, no hagas commits, no subas nada, no crees cuentas. Sin generadores de imágenes: cada línea sale de tu código.
- Tope orientativo: 2 horas. Es mejor entregar dos objetos muy bien que cuatro a medias; si recortas, dilo.

- **Comparación limpia:** no abras `proyectos/02_trazo_natural/prueba_astra_objetos/`, `prueba_astra_hoja/`, `prueba_astra_recamara/`, `docs/COMO_DIBUJAMOS.md`, `docs/adr/ADR-003*` ni los encargos 31, 32 y 33. Ahí está el trabajo de Astra.
- **Tus ojos:** en este encargo sí miras tú mismo tus dibujos, con la herramienta Read. No uses la visión local.
- Trabaja tú solo: no llames a Codex ni lances otros agentes. No edites `RUN_ACTIVE.md`, `ENFOQUE.md`, `HUMAN_DECISIONS.md` ni la memoria; de eso se encarga el director.
- Para correr código usa `python -I ...` desde la raíz del proyecto, sin `cd`.

## Entregables, en español sencillo

- `lamina_antes_despues.png`: los cuatro objetos, antes y después. Es lo primero que verá el usuario; que se lea bien.
- Una carpeta por objeto con sus 3 vistas en grande (mínimo 1600 px de ancho) y las versiones anteriores.
- `sala.png`, 1920 × 1080.
- `generar.py` con el comando para repetirlo.
- `RECETA.md`, una página: qué decisiones hicieron más convincente al objeto y cuáles sirven para los demás de la casa.
- `RESULTADO.md`, una página: qué sigue sin convencer, fuentes y comprobaciones (APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA). **Si convence o no, lo decide el usuario.**
