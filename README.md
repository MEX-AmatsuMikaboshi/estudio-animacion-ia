# Estudio de Animación IA

Un estudio de animación estilo anime hecho con agentes de IA que **dibujan trazo por trazo, sin generadores de imágenes**. La meta a largo plazo son series y películas.

Este repositorio empieza en el **reinicio del 28 de noviembre de 2026**: líneas y figuras simples primero, como aprende un niño, y de ahí a objetos, escenas y movimiento. Los intentos anteriores no están aquí.

## Lo nuevo (12 de diciembre de 2026): otra forma de dibujar

Es la que más le ha gustado al autor: "es un cambio abismal". La regla completa está en **[docs/COMO_DIBUJAMOS.md](docs/COMO_DIBUJAMOS.md)**.

![Recámara dibujada por código con la nueva regla](proyectos/02_trazo_natural/prueba_astra_recamara/recamara_1.png)

![La misma recámara, la pared de enfrente](proyectos/02_trazo_natural/prueba_astra_recamara/recamara_2.png)

Qué cambió, en corto:

- El modelo 3D lleva las **piezas reales** del mueble (postes, travesaños, bisagras, dobladillos), no cajas lisas.
- Una **pluma programada** saca el contorno de qué pieza está adelante. El agente decide una por una las líneas de adentro: pliegues, vetas y costuras.
- Cada imperfección tiene una **causa**: peso, uso o material. Ya no hay temblor al azar.
- El agente **mira su propio dibujo** a tamaño completo, anota lo que se ve falso y lo corrige al menos dos veces.

Dos agentes trabajan con la misma regla y en cuartos distintos, para comparar:

| Agente | Qué dibujó | Dónde (en `proyectos/02_trazo_natural/`) |
|---|---|---|
| GPT-6.3 Astra | Primeros cuatro muebles; [antes y después](proyectos/02_trazo_natural/prueba_astra_objetos/lamina_antes_despues.png) | `prueba_astra_objetos` |
| GPT-6.3 Astra | Recámara de la mamá | `prueba_astra_recamara` |
| GPT-6.3 Astra | Baño | `prueba_astra_bano` |
| GPT-6.3 Astra | Lavandería | `prueba_astra_lavanderia` |
| GPT-6.3 Astra | Bodega | `prueba_astra_bodega` |
| GPT-6.3 Astra | Comedor; aparte, [dos versiones de sus cortinas](proyectos/02_trazo_natural/prueba_comedor_cortinas/RESULTADO.md) | `prueba_astra_comedor` |
| GPT-6.3 Astra | Entrada y patio | `prueba_astra_patio` |
| GPT-6.3 Astra | Cosas de la cocina y plancha con burro | `prueba_astra_cocina` |
| Claude Opus 5.5 | Primeros muebles, sin haber visto lo de Astra | `prueba_claude_objetos` |
| Claude Opus 5.5 | Sala | `prueba_claude_sala`, corregida en `prueba_claude_casa` |
| Claude Opus 5.5 | Cocina corregida y cuarto del hijo | `prueba_claude_cuarto` |
| Claude Opus 5.5 | Doce objetos corregidos; [antes y después](proyectos/02_trazo_natural/prueba_claude_correcciones/lamina_antes_despues.png) | `prueba_claude_correcciones` |

![Huevos rancheros a medio hacer](proyectos/02_trazo_natural/prueba_astra_cocina/cocinando_1.png)

![La bodega](proyectos/02_trazo_natural/prueba_astra_bodega/bodega_1.png)

![El patio](proyectos/02_trazo_natural/prueba_astra_patio/patio_1.png)

![El cuarto del hijo](proyectos/02_trazo_natural/prueba_claude_cuarto/cuarto/cuarto_2.png)

Cada cuarto trae un `REVISION_DIRECTOR.md` con lo que todavía se ve falso.

### El catálogo nuevo: 61 objetos

Cada objeto tiene ficha, hoja de 16 vistas y un video dando la vuelta. Todos esperan el visto bueno del autor. El inventario por cuarto está en [CASA.md](proyectos/02_trazo_natural/catalogo_casa/CASA.md).

![Los 61 objetos](proyectos/02_trazo_natural/catalogo_casa/lamina_general.png)

![La bicicleta en 16 vistas](proyectos/02_trazo_natural/catalogo_casa/bodega/bicicleta/hoja_vistas.png)

## Por dónde empezar

1. [VISION_DEL_ESTUDIO.md](VISION_DEL_ESTUDIO.md): la meta y lo que ha ido opinando el autor.
2. [ENFOQUE.md](ENFOQUE.md): qué se hace ahora y qué está en pausa.
3. [Catálogo nuevo de la casa](proyectos/02_trazo_natural/catalogo_casa/CASA.md): 61 objetos con la regla nueva. El [anterior](proyectos/02_trazo_natural/catalogo_objetos/INDICE.md) tiene 68.
4. [INDEX.md](INDEX.md): mapa del proyecto. Algunas rutas llevan a material que no se subió.

## Cómo funciona

**Ahora** (desde el 11 de diciembre de 2026):

1. El agente escribe cómo está armado el objeto, dónde pesa y dónde se usa.
2. Modela sus piezas en 3D con Python.
3. Una pluma programada (`tinta.py`) dibuja el contorno y las líneas interiores.
4. El agente mira el resultado, lo corrige y lo prueba dentro de un cuarto.

No hay generador de imágenes en ningún paso, y corre solo con el procesador.

**Antes:** un modelo 3D sencillo, un «director» que elegía las líneas y la «mano», una red entrenada con trazos humanos, o la tinta digital para trazarlas. El [catálogo](proyectos/02_trazo_natural/catalogo_objetos/INDICE.md) y los videos se hicieron así. Ese camino quedó en pausa.

Un Claude dirige y revisa; Astra (por Codex) y otro Claude dibujan; el autor decide.

## Qué mirar, en orden

| Etapa | Carpeta en `proyectos/02_trazo_natural/` |
|---|---|
| Trazos y figuras | `nivel_0_datos` a `nivel_3_rasgos` |
| Objetos en 3D | `nivel_4_3d`, `catalogo_objetos` |
| Movimiento | `nivel_5_movimiento`, `nivel_12_peso_en_movimiento`, `nivel_13_interacciones` |
| Línea limpia y escenas | `nivel_8_linea_limpia`, `nivel_9_fondos`, `nivel_10_escenas` |
| Materiales y efectos | `nivel_11_materiales`, `nivel_14_efectos` |
| Cortos de prueba | `nivel_15_corto` |
| Cómo dibujan los profesionales | `estudio_referencias` |
| Prueba de animación con Astra | `prueba_astra_hoja` |
| **Lo más reciente: la nueva regla** | `catalogo_casa` y las carpetas `prueba_astra_*` y `prueba_claude_*` de la tabla de arriba |

## Problemas abiertos

Aquí es donde más ayuda una revisión:

- **El movimiento no se siente natural**, aunque pase los exámenes. Ejemplo: [el periódico con viento](proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/periodico/RESULTADO.md).
- **Al girar un objeto, lo plano se apaga en un solo cuadro** cuando queda de canto, y las telas ganan y pierden líneas. El resto de la línea no tiembla. Adelgazar las marcas antes del perfil ([receta](proyectos/02_trazo_natural/prueba_astra_cocina/RECETA_8.md)) suaviza las de adentro, pero no el contorno ([medidas](proyectos/02_trazo_natural/prueba_claude_correcciones/RESULTADO.md)). Medidas en [PRUEBA_VUELTA.md](proyectos/02_trazo_natural/catalogo_casa/PRUEBA_VUELTA.md). Falta probar la cámara moviéndose dentro de un cuarto.
- **Las telas y los plásticos** son lo más difícil: cobijas, manteles, garrafones.
- **El catálogo anterior todavía se ve cuadrado.** Los muebles de la casa ya se rehicieron; faltan los objetos chicos.
- **APROBADA en un examen no quiere decir que se vea bien.** Los exámenes miden cosas como choques y tapado; la naturalidad la juzga una persona.

## Qué no se incluye

- Imágenes de terceros, como las de Studio Ghibli, ni láminas que las contengan. Por eso algunos enlaces no abren.
- Datos de entrenamiento y redes intermedias. Solo está la mano de producción, así que varios guiones no corren tal cual.
- Lo anterior al reinicio. Algunas herramientas todavía lo mencionan.

## Créditos de datos

- [Quick, Draw!](https://github.com/googlecreativelab/quickdraw-dataset), de Google Creative Lab, CC BY 4.0: trazos humanos para entrenar y comparar.
- [OpenSketch](https://repo-sam.inria.fr/d3/OpenSketch/), de Gryaditskaya y otros, 2019, CC0: bocetos de diseñadores.

Todavía no hay licencia para reutilizar este proyecto.
