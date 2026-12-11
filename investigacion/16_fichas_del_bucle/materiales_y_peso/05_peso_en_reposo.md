---
id: objetos.peso.reposo
titulo: Peso en reposo - lo que se hunde, se escurre y se apachurra
tipo: regla
etapa: genga
roles: [dibujante, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - requiere: objetos.contacto
  - se_relaciona_con: objetos.material.telas
  - se_relaciona_con: objetos.peso.caida
  - se_relaciona_con: objetos.material.fibras
etiquetas: [peso, hundimiento, aplastar, squash, volumen, cojin, colchon, almohada, carton, cobija, cuerda, comba, reposo]
fuentes: [Lasseter 1987 p. 36 §2.1, Thomas y Johnston p. 47, Guia Disney NOMA p. 12, The Met 38.37.237, Palmie (Nasuko) TIPS 1676, IIT Bombay fig. 1.10, IKEA MALM, pruebas T45 T46 T47 T52 T61 T69 T75]
---

# Peso en reposo: lo que se hunde, se escurre y se apachurra

Un objeto quieto también muestra cuánto pesa: **lo que está debajo cede**, la tela **cuelga** y lo blando **se ensancha** al aplastarse. Esta ficha junta los casos quietos (o la pose final) de T45, T46, T47, T52, T61, T69 y T75. Todos los números son de nuestros modelos: el bucle los eligió para que se lean en línea y luego los midió. Sirven como punto de partida, no como física real.

## La regla de fondo: lo flexible cede, lo rígido no

- **Fuente confirmada.** John Lasseter (SIGGRAPH 1987, p. 36, §2.1 «Squash and Stretch»): cuando un objeto tiene partes de distintos materiales, **las flexibles se aplastan más y las rígidas menos**; y, por mucho que se aplaste o estire, **su volumen se mantiene**.
- **Fuente confirmada.** Thomas y Johnston, *The Illusion of Life* (Abbeville, 1981), p. 47: lista de los principios de animación, el primero es aplastar y estirar (cita verificada en un documento de UNC Charlotte).
- [DECISIÓN DE DISEÑO] Aplicado a objetos quietos: **el libro, el celular o la caja conservan su forma; lo que cambia es el cojín, el colchón o la cobija de abajo**. El bucle aclara que aplicar "volumen constante" a una espuma es una convención de dibujo, no una propiedad física de la espuma.

## Lo blando se ensancha cuando se hunde

[MEDIDO] Ejemplos de nuestras pruebas:

| Caso | Antes | Con carga | Ruta |
|---|---|---|---|
| Cojín bajo un bloque (T45) | Centro 95 mm, ancho 380 mm | Centro 63 mm, ancho 398 mm | `proyectos/02_trazo_natural/nivel_11_materiales/RESULTADO.md` |
| Almohadas sobre el colchón (T45) | 126 mm de alto (modelo anterior) | 92,0 y 100,8 mm, caras abultadas, tocan la cabecera | mismo |
| Colchón entre costuras (T45) | — | El costado sobresale 10 mm por lado respecto de la costura superior | mismo |
| Caja de cartón con un libro (T69) | Tapa a 235 mm | Tapa a 213 mm; el frente se abomba y se quiebra en dos sitios | `proyectos/02_trazo_natural/nivel_11_materiales/muestrario_3/RESULTADO.md` |

- [CÁLCULO] El cojín pierde un 34 % de altura y gana un 5 % de ancho: al aplastarse se ensancha, como pide la regla del volumen.
- [DECISIÓN DE DISEÑO] Para dibujar el cojín cargado, el bucle junta la base del bloque con el hundimiento y abre **unos pocos pliegues hacia afuera**. En las almohadas, la cara aplanada se junta con la cabecera y el bulto se corre hacia adelante.
- Ejemplo de uso en el catálogo: la mochila medio vacía cede 25 mm hacia dentro por encima del bolsillo y la parte baja conserva su volumen (`proyectos/02_trazo_natural/catalogo_objetos/mochila_lona/RESULTADO.md`).

## Cuánto hundimiento queda al final

Cuando algo cae sobre una superficie blanda, primero la hunde de más y luego se asienta. [MEDIDO] Valores elegidos y medidos por el bucle:

| Caso | Hundimiento máximo | Hundimiento final | Final ÷ máximo [CÁLCULO] |
|---|---:|---:|---:|
| Libro sobre cojín, desde 420 mm (T47) | 58 mm | 42 mm | 0,72 |
| Libro sobre cojín de sofá, desde 245 mm (T61) | 66 mm | 48 mm | 0,73 |
| Libro sobre la cama (T52) | 49 mm | 32 mm | 0,65 |
| Celular sobre la cama (T52) | 9,5 mm | 7 mm | 0,74 |
| Colchón bajo una almohada que rebota (T47) | 45 mm | 11 mm | 0,24 |

Rutas: `proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/RESULTADO.md`, `proyectos/02_trazo_natural/nivel_13_interacciones/sala/RESULTADO.md`, `proyectos/02_trazo_natural/nivel_13_interacciones/RESULTADO.md`.

- [CÁLCULO] Patrón de estas pruebas: un objeto **pesado y pequeño que se queda encima** conserva unas **tres cuartas partes** del hundimiento máximo; un objeto **ligero y blando** (la almohada) deja apenas **una cuarta parte**. Lo más pesado hunde más; el celular apenas marca.
- [DECISIÓN DE DISEÑO] Alrededor del objeto hundido aparecen **pliegues cortos** en la tela (cobija, funda del cojín), concentrados junto a la zona plana que aprieta.

## Lo que cuelga: la tela se escurre por el borde

- [MEDIDO] Cobija de la cama (T45): baja por el costado y el pie; su punto más bajo queda unos **36 cm** bajo la superficie del colchón. Arriba queda casi lisa y **la inclinación de los trazos empieza en el canto**.
- [MEDIDO] Toalla sobre la barra del baño (T46): baja **384,8 mm**. Mantel de la cocina (T46): baja **331,7 mm** desde el tablero, con **un pico en la esquina**. Rutas: `proyectos/02_trazo_natural/nivel_11_materiales/RESULTADO.md` y `.../lugares/RESULTADO.md`.
- **Dibujo humano confirmado como obra.** The Met, 38.37.237 (cortinas británicas, principios del siglo XIX, dominio público). Según el bucle, ahí los pliegues se alargan bajo la barra, se juntan donde tira la atadura y se enciman cerca del suelo. No miré la imagen.
- **Fuente confirmada.** Palmie (Nasuko, TIPS 1676): los pliegues por tirón aparecen donde se aplica el esfuerzo.

## Lo que se comba: la cuerda con peso

- [CÁLCULO] En el tendedero (T75), entre postes separados 3 320 mm, la cuerda sola baja **7,0 mm** al centro; con las prendas, su punto más bajo queda **112,8 mm** bajo los apoyos. La cuerda hace una curva con un **quiebre de pendiente en cada pinza**. Los pesos y la tensión son [DECISIÓN DE DISEÑO]. Ruta: `proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/tendedero/RESULTADO.md`.
- **Fuente del bucle (no la pude abrir).** IIT Bombay, apuntes de CE 317, fig. 1.10, p. 10: equilibrio de un cable con tensión horizontal constante y carga vertical.

## Para el agente

- SI un objeto duro descansa sobre algo blando ENTONCES el objeto duro no cambia de forma; la superficie de abajo se hunde bajo él y se ensancha un poco hacia los lados.
- SI aplastas algo blando (cojín, almohada, colchón) ENTONCES reduce su altura y aumenta su ancho: no debe perder volumen aparente.
- SI el objeto se quedó encima después de caer ENTONCES deja unas tres cuartas partes del hundimiento máximo; SI era ligero y rebotó ENTONCES deja poco (una cuarta parte). [DECISIÓN DE DISEÑO del bucle]
- SI hay tela apretada por un objeto ENTONCES dibuja pocos pliegues cortos junto a la zona plana que aprieta, abiertos hacia afuera.
- SI una tela cuelga de un borde ENTONCES déjala casi lisa arriba, empieza la inclinación de los trazos en el canto y forma un pico en cada esquina.
- SI una caja de cartón carga peso ENTONCES baja un poco la tapa y quiebra el frente en uno o dos sitios.
- SI una cuerda carga cosas ENTONCES combarla más, con un cambio de pendiente donde cuelga cada peso.

## Errores comunes

- El objeto "flota" sobre el cojín o la cama sin hundirlo.
- El objeto duro se deforma junto con el blando.
- Lo blando se hunde sin ensancharse: parece que perdió relleno.
- La cobija o el mantel quedan tiesos sobre el borde, sin caer por el costado.
- La cuerda del tendedero recta con prendas colgadas.
- Pliegues repartidos por toda la tela en lugar de nacer del punto de apoyo.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| John Lasseter, «Principles of Traditional Animation Applied to 3D Computer Animation», *Computer Graphics* 21(4), 1987, p. 36, §2.1. https://www.cs.utexas.edu/~fussell/courses/cs384g-fall2011/projects/animator/lasseter.pdf#page=2 | Lo flexible se aplasta más; volumen constante | Confirmada el 2026-12-04 (leí el texto del PDF) |
| Frank Thomas y Ollie Johnston, *The Illusion of Life*, p. 47 (ed. 1981); el bucle cita la ed. 1995, ISBN 9780786860708. https://exhibits.charlotte.edu/files/original/9d6e4a39a1e20fd877aef1fe6bb3ae2bed28313a.pdf | Lista de principios | Confirmada el 2026-12-04 la cita a la p. 47 (Abbeville, 1981) |
| Disney Educational Productions, guía NOMA, p. 12. https://a.dolimg.com/media/en-US/disneyeducationalproductions/noma/pdf/DE1775_NOMA_TG.pdf | Sugerir volumen al deformar | Solo del bucle (el servidor no respondió). Ojo: T47 enlaza `#page=5` y el archivo de fuentes `#page=12` |
| The Met, 38.37.237. https://www.metmuseum.org/art/collection/search/386998 | Pliegues de cortina colgada | Confirmada el 2026-12-04 como obra de dominio público |
| Nasuko, serie de Palmie #11. https://tips.clip-studio.com/en-us/articles/1676 | Pliegues donde hay esfuerzo | Confirmada el 2026-12-04 |
| IIT Bombay, CE 317, fig. 1.10, p. 10. https://www.civil.iitb.ac.in/~minamdar/ce317/Lectures/Introductory.pdf#page=11 | Cable con carga | Solo del bucle (el PDF era demasiado grande para abrirlo) |
| IKEA, MALM (laterales ajustables) y montaje pp. 17–19 | Base de la cama | Solo del bucle |

## Pendiente de verificar

- Todos los hundimientos y tiempos son [DECISIÓN DE DISEÑO] medidos después; no hay fuente que dé cifras para un cojín o un colchón reales.
- Naturalidad comparada con trazos humanos de la misma acción: **NO EJECUTADA** (T61).
