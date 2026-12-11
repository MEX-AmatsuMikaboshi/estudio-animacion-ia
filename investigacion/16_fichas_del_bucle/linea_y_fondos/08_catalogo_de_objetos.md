---
id: catalogo.objetos
titulo: El catálogo de objetos - cómo se usa y cómo se verifica
tipo: procedimiento
etapa: diseno
roles: [director, dibujante, revisor]
nivel: fundamento
estado: borrador
relaciones:
  - se_verifica_con: linea.contra_humanos
  - se_relaciona_con: fondos.lugares
  - se_relaciona_con: linea.cantos_redondeados
  - se_relaciona_con: objetos.material.duros
  - se_relaciona_con: sb.perspectiva
etiquetas: [catalogo, utileria, prop, hoja_de_modelo, 24_vistas, vuelta, guion, variante, verificacion, medidas, objetos_cotidianos]
fuentes: [Visión del estudio 2026-12-01, Toon Boom Job Descriptions, IKEA PIGGÅL 505.618.28, Kohler K-2210-G p. 2, Kohler K-13474 p. 3, OpenSketch, catalogo_objetos FORMATO.md e INDICE.md]
---

# El catálogo de objetos: cómo se usa y cómo se verifica

El catálogo es el **repertorio de objetos cotidianos** del estudio: cada uno se puede ver desde 24 ángulos, girar en video y volver a generar con otras medidas. Sirve para armar fondos y escenas sin redibujar cada objeto desde cero. Esta ficha explica qué trae cada entrada, cómo se usa y qué comprueban (y qué **no** comprueban) sus pruebas.

## Para qué sirve

- El usuario quiere un **repertorio de modelos dibujados desde todas las perspectivas**, listos para una serie o como punto de partida: "si algún día queremos hacer algo con un lavabo o un cepillo de dientes, que ya haya uno en la biblioteca". También dijo que entre más repertorio tenga la mano, más podrá combinar objetos en un dibujo. Fuente: `VISION_DEL_ESTUDIO.md` (2026-12-01 y 2026-12-02).
- **Fuente del bucle (no la pude abrir).** Toon Boom, *Job Descriptions*, apartados de diseño de utilería y *Clean-Up Artist*: el diseño fija la complejidad de cada pieza y la limpieza sigue la **hoja de modelo** de la producción. El catálogo cumple ese papel de hoja de modelo para la utilería.

## Qué trae cada entrada

[DECISIÓN DE DISEÑO] Cada objeto tiene una carpeta con nombre corto y estable. Ruta: `proyectos/02_trazo_natural/catalogo_objetos/FORMATO.md`.

| Archivo | Qué contiene |
|---|---|
| `guion.json` | El objeto, su constructor 3D, sus medidas en milímetros, la semilla y la cámara. Es lo que se edita para hacer una variante |
| `ficha.md` | Partes, medidas (reales y de diseño), fuentes, orden de construcción y comando para regenerar |
| `hoja_vistas.png` | **24 vistas**: tres alturas de cámara por ocho giros, cada 45° |
| `vuelta.mp4` | Primero se dibuja trazo a trazo; luego da una vuelta completa a una altura y otra más alta |
| `examen.json` | Criterios, estado de cada prueba y resultados por vista |
| `RESULTADO.md` | Resumen del examen y lo que se vio en la hoja o la tira |

- [MEDIDO] El índice tiene **62 entradas** en 15 tandas, de la taza y el balón hasta la mochila y el estuche escolar. Ruta: `catalogo_objetos/INDICE.md`.

## Cómo se usa

1. **Buscar** el objeto en `catalogo_objetos/INDICE.md` (está ordenado por tandas y lugares: cocina, recámara, calle, parque, sala, salón, estación, tiendita, útiles).
2. **Ver** la hoja de 24 vistas para escoger el ángulo.
3. **Cambiar medidas** si hace falta: copiar `guion.json`, editar las medidas en milímetros y regenerar en una carpeta aparte. Ejemplo de la taza (desde la raíz del estudio, en CPU): `python -B -I proyectos/02_trazo_natural/catalogo_objetos/taza/generar.py <copia_del_guion.json> --salida <carpeta>`. Con `--solo-hoja` se revisan rápido las 24 vistas. Ruta: `catalogo_objetos/taza/ficha.md`.
4. **Respetar las restricciones** de cada ficha. Por ejemplo, en la taza los anclajes del asa deben quedar dentro de la pared.
5. **Colocar** el objeto en un lugar con la misma cámara del cuarto ([[fondos.lugares]]). La cocina, la recámara, la sala y el salón ya usan los guiones del catálogo.

## Medidas reales y medidas de dibujo

- [DECISIÓN DE DISEÑO] Cada ficha separa las **medidas publicadas** de un producto real de las **dimensiones elegidas** para el dibujo, con las marcas del estudio: [DECISIÓN DE DISEÑO], [CÁLCULO], [MEDIDO] y [SIN VERIFICAR] [DATO NO VERIFICADO]. Ruta: `catalogo_objetos/FORMATO.md`.
- **Fuente confirmada.** IKEA México, taza PIGGÅL, artículo 505.618.28: 7 cm de alto, 9 cm de diámetro y 30 cl. La taza del catálogo mide 72 mm de alto y 88 mm de diámetro [DECISIÓN DE DISEÑO]; [CÁLCULO] le caben unos 298 ml. Ruta: `catalogo_objetos/taza/ficha.md`.
- **Fuente confirmada.** Kohler, ficha del lavabo Caxton K-2210-G, p. 2: taza de 432 × 356 mm, 112 mm de profundidad y desagüe de 44 mm. La cubierta del dibujo (620 × 535 × 26 mm) es [DECISIÓN DE DISEÑO]. Ruta: `catalogo_objetos/lavabo/ficha.md`.
- **Fuente del bucle (no la abrí).** Kohler K-13474, p. 3: medidas del grifo de cuello de cisne del lavabo.
- Los espesores de pared, los radios y las piezas pequeñas casi nunca están publicados: van como [SIN VERIFICAR] o [DECISIÓN DE DISEÑO].

## Cómo se verifica cada entrada

[DECISIÓN DE DISEÑO] Pruebas comunes de todas las entradas. Ruta: `catalogo_objetos/FORMATO.md`.

| Prueba | Qué comprueba | Límite |
|---|---|---|
| **Forma** | Que los trazos de la mano sigan la guía 3D | Error medio por vista ≤ 2 % del tamaño del dibujo |
| **Visibilidad** | Que lo tapado no se dibuje: dos métodos (rayo 3D y profundidad proyectada) deben coincidir | Cero desacuerdos |
| **Cierre de la vuelta** | Que al volver a la misma cámara salga el mismo dibujo | 1 % del tamaño proyectado |
| **Naturalidad** | Movimiento y tiempos de la mano, contra un grupo de control de OpenSketch | Se reporta junto al control humano (en la taza, 86,3 contra 86,3 sobre 100) |
| **Juez** | Un clasificador que intenta separar trazos nuestros de humanos | Solo diagnóstico |
| **Variante** | Que cambiar una medida del guion cambie el dibujo y siga pasando visibilidad | Una por entrada |

- Estados posibles: **APROBADA, FALLIDA, NO EJECUTADA y BLOQUEADA**. Toda entrada queda como **propuesta** para revisión del usuario.
- [DECISIÓN DE DISEÑO] Un verificador común revisa enlaces, hojas, que los MP4 se reproduzcan, una variante de cada guion y controles propios de algunos objetos (el barrido de la puerta, la cara visible de la rueda, las barras de la alcantarilla, que un rayo pase por el desagüe del lavabo). Comando desde la raíz: `python -B -I proyectos/02_trazo_natural/catalogo_objetos/verificar_catalogo.py`. El resultado queda en `catalogo_objetos/verificacion.json`.
- [MEDIDO] Ejemplos: en la primera tanda, el mayor error medio por vista fue 0,4965 %; la naturalidad de los contornos fue de 79,9 a 86,5 sobre 100, con el control humano en 86,3. En la taza, cambiar el alto de 72 a 78 mm modificó 22 287 píxeles de la vista alta y mantuvo cero desacuerdos. Rutas: `catalogo_objetos/INDICE.md` y `catalogo_objetos/taza/RESULTADO.md`.

## Lo que las pruebas no dicen

- El error de **forma** compara la mano con **su propia guía 3D**, no con el objeto real. Si la guía está mal (por ejemplo, un grifo con medidas correctas pero mal encuadrado), la prueba igual aprueba.
- La **naturalidad** mide cómo se mueve la mano, no cómo se ve la tinta final ([[linea.contra_humanos]]).
- La **revisión externa** (personas) está **NO EJECUTADA** en las entradas.
- Que un objeto pase las pruebas no quiere decir que su **material** se reconozca: el metal no se reconoció en ninguna prueba ([[objetos.material.duros]]).
- Las hojas se dibujaron con la línea vigente de cada tanda: las primeras tandas con el boceto de la mano, la cocina con la línea limpia y la recámara en adelante con la línea v2. La propuesta T70 **no** se aplicó al catálogo.

## Para el agente

- SI necesitas un objeto cotidiano en una escena ENTONCES búscalo primero en `catalogo_objetos/INDICE.md` antes de construir uno nuevo.
- SI necesitas otras medidas ENTONCES copia el `guion.json`, cambia solo las medidas en milímetros y regenera en otra carpeta; no edites el original.
- SI agregas un objeto nuevo ENTONCES crea los seis archivos del formato, separa medidas reales de las de diseño y corre el verificador común.
- SI una medida no viene de una ficha comercial ENTONCES márcala [DECISIÓN DE DISEÑO] o [SIN VERIFICAR].
- SI el objeto "se ve raro" aunque pasó las pruebas ENTONCES revisa la guía 3D y la cámara: las pruebas no miran si se parece al objeto real.
- SI vas a decir que una entrada está terminada ENTONCES di que es propuesta: falta la revisión del usuario.

## Errores comunes

- Construir otra vez un objeto que ya está en el catálogo.
- Cambiar medidas en el `guion.json` original y perder la versión verificada.
- Presentar una medida de diseño como si fuera del fabricante.
- Leer "naturalidad 86/100" como "se ve humano".
- Olvidar las restricciones de la ficha (asa fuera de la pared, piezas que se atraviesan).

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| `VISION_DEL_ESTUDIO.md`, «Un catálogo de objetos cotidianos» | Para qué quiere el usuario el catálogo | Documento del estudio |
| Toon Boom, *Job Descriptions*. https://learn.toonboom.com/modules/animation-workflow/topic/job-descriptions | Diseño de utilería y hoja de modelo | Solo del bucle (403) |
| IKEA México, PIGGÅL, artículo 505.618.28. https://www.ikea.com/mx/es/p/piggal-taza-blanco-verde-50561828/ | 7 cm de alto, 9 cm de diámetro, 30 cl | Confirmada el 2026-12-04 |
| Kohler, *Caxton K-2210-G*, p. 2. https://techcomm.kohler.com/techcomm/pdf/K-2210-G_spec_US-CA_Kohler_en.pdf#page=2 | 432 × 356 mm, 112 mm de profundidad, desagüe de 44 mm | Confirmada el 2026-12-04 (leí el texto del PDF; el bucle cita pp. 2 y 3) |
| Kohler, *K-13474*, p. 3. https://techcomm.kohler.com/techcomm/pdf/K-13474_spec_US-CA_Kohler_en.pdf#page=3 | Medidas del grifo | Solo del bucle |
| Gryaditskaya et al., *OpenSketch*, *ACM TOG* 38(6), 2019. DOI 10.1145/3355089.3356533 | Grupo de control de la naturalidad | CC0 y datos bibliográficos confirmados el 2026-12-04 |

## Pendiente de verificar

- Revisión de las entradas por personas: **NO EJECUTADA**.
- Regenerar las hojas antiguas con la línea que apruebe el usuario (v2, o T70 si la aprueba).
- Una fuente de anime sobre cómo se hacen y se usan las hojas de utilería (小物設定) en un estudio: [SIN VERIFICAR].
