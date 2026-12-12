# Encargo 31 (GPT-6.3 Astra, xhigh): una hoja de papel que cae y se siente como papel

## Contexto

El usuario quiere un catálogo de **movimientos** bien hechos, para reutilizarlos con otros objetos. Antes de eso, quiere ver de qué eres capaz con **uno**: una hoja de papel que cae y se posa.

Rechazó lo que ya hay: "se veía como que una hoja volaba y se le pega al bote de basura y luego se caía, no se veía nada natural". Es `proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/periodico/` (mira `tira.png`, `periodico.mp4` y `generar.py`). Pasó todos sus exámenes (cero choques, visibilidad correcta) y aun así está tiesa: son poses clave con relleno automático entre ellas. **Aprobar medidas no es el objetivo; que una persona crea que es papel, sí.**

También dice que los dibujos se ven "cuadrados" o "demasiado perfectos". Quiere que parezcan de verdad, dentro del dibujo animado, sin realismo.

Lee `AGENTS.md`, `VISION_DEL_ESTUDIO.md` y `investigacion/14_trazo_natural/movimiento/como_se_anima.md`. El usuario autorizó esta prueba el 2026-12-11; lo demás de `ENFOQUE.md` sigue igual y la animación sigue en pausa fuera de aquí.

## Qué entregar

Un video de 4 a 7 s, 1920 × 1080, 24 fps: una hoja tamaño carta se suelta en el aire, cae, llega al piso y queda quieta. Solo línea, fondo mínimo (piso y algo que dé escala), cámara fija que deje ver todo el recorrido. Sin personajes ni manos.

Tú decides el método (simulación, animación por poses, mezcla, dibujo cuadro por cuadro). Puedes reutilizar el código del estudio o escribir uno propio. No hay obligación de usar la red de la mano.

## Cómo trabajar

1. Investiga poco y bien: cómo cae una hoja real y cómo lo resuelven los animadores. Cita la fuente con URL (y página o minuto). Lo que no puedas comprobar va como [SIN VERIFICAR]. Nada de descargas piratas ni de calcar animación ajena.
2. Antes de animar, escribe en `CRITERIO.md` de 5 a 8 cosas que **se ven** en una hoja real y que faltan en el periódico.
3. Haz una primera versión. Saca una tira de cuadros y **míralos tú mismo**, también seguidos. Anota lo que delata que es de computadora y corrígelo. Repite al menos dos veces; guarda cada versión (`v1.mp4`, `v2.mp4`…).
4. La línea: de persona que dibuja en computadora. Limpia, sin temblor al azar ni contorno de regla, y estable entre cuadros (que no hierva).
5. Deja el movimiento separado del objeto: un archivo de datos y una función que se puedan aplicar a otra lámina cambiando tamaño, peso y rigidez. Demuéstralo con una servilleta en `servilleta.mp4`. Si no se reutiliza bien, dilo.

## Límites

- Escribe **solo** en `proyectos/02_trazo_natural/prueba_astra_hoja/` (créala). No modifiques ni borres nada más.
- **Solo procesador.** Nada de GPU, CUDA ni Ollama: la PC se apaga. Pon `CUDA_VISIBLE_DEVICES=-1` y no uses más de la mitad de los núcleos.
- No instales paquetes, no hagas commits, no subas nada y no crees cuentas.
- Tope orientativo: 90 minutos. Si algo se atora, entrega lo mejor que tengas y dilo.

## Entregables, en español sencillo

- `hoja_final.mp4`, `tira_final.png`, `servilleta.mp4` y las versiones anteriores.
- `generar.py`, con el comando para repetirlo, y los datos del movimiento.
- `RESULTADO.md`, de una página: qué cambió entre versiones y por qué, qué sigue sin verse natural, fuentes y qué debe mirar el usuario. **No digas que es natural: eso lo decide él.** Marca cada comprobación como APROBADA, FALLIDA, NO EJECUTADA o BLOQUEADA.
