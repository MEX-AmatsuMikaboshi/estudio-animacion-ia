# Estudio de Animación IA

Un estudio de animación estilo anime hecho con agentes de IA que **dibujan trazo por trazo, sin generadores de imágenes**. La meta a largo plazo son series y películas.

Este repositorio empieza en el **reinicio del 28 de noviembre de 2026**: líneas y figuras simples primero, como aprende un niño, y de ahí a objetos, escenas y movimiento. Los intentos anteriores no están aquí.

## Por dónde empezar

1. [VISION_DEL_ESTUDIO.md](VISION_DEL_ESTUDIO.md): la meta y lo que ha ido opinando el autor.
2. [ENFOQUE.md](ENFOQUE.md): qué se hace ahora y qué está en pausa.
3. [Catálogo de objetos](proyectos/02_trazo_natural/catalogo_objetos/INDICE.md): 68 entradas.
4. [INDEX.md](INDEX.md): mapa del proyecto. Algunas rutas llevan a material que no se subió.

## Cómo funciona

1. Cada objeto tiene un modelo 3D sencillo que sirve de guía.
2. El «director» decide qué líneas se ven desde la cámara y en qué orden van.
3. La «mano», una red entrenada con trazos humanos, o la tinta digital dibuja cada línea.
4. Los cuadros se arman en video. Un examen comprueba medidas, contactos y visibilidad.

Claude dirige y revisa; Codex hace el trabajo pesado; el autor decide.

## Qué mirar, en orden

| Etapa | Carpeta en `proyectos/02_trazo_natural/` |
|---|---|
| Trazos y figuras | `nivel_0_datos` a `nivel_3_rasgos` |
| Objetos en 3D | `nivel_4_3d`, `catalogo_objetos` |
| Movimiento | `nivel_5_movimiento`, `nivel_12_peso_en_movimiento`, `nivel_13_interacciones` |
| Línea limpia y escenas | `nivel_8_linea_limpia`, `nivel_9_fondos`, `nivel_10_escenas` |
| Materiales y efectos | `nivel_11_materiales`, `nivel_14_efectos` |
| Cortos de prueba | `nivel_15_corto` |
| Lo más reciente | `estudio_referencias` |

## Problemas abiertos

Aquí es donde más ayuda una revisión:

- **El movimiento no se siente natural**, aunque pase los exámenes. Ejemplo: [el periódico con viento](proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/periodico/RESULTADO.md).
- **Los objetos se ven cuadrados o demasiado perfectos.** Falta que se sientan de verdad sin volverse realistas.
- **APROBADA en un examen no quiere decir que se vea bien.** Los exámenes miden cosas como choques y tapado; la naturalidad la juzga una persona.

## Qué no se incluye

- Imágenes de terceros, como las de Studio Ghibli, ni láminas que las contengan. Por eso algunos enlaces no abren.
- Datos de entrenamiento y redes intermedias. Solo está la mano de producción, así que varios guiones no corren tal cual.
- Lo anterior al reinicio. Algunas herramientas todavía lo mencionan.

## Créditos de datos

- [Quick, Draw!](https://github.com/googlecreativelab/quickdraw-dataset), de Google Creative Lab, CC BY 4.0: trazos humanos para entrenar y comparar.
- [OpenSketch](https://repo-sam.inria.fr/d3/OpenSketch/), de Gryaditskaya y otros, 2019, CC0: bocetos de diseñadores.

Todavía no hay licencia para reutilizar este proyecto.
