---
id: objetos.peso.caida
titulo: Peso en movimiento - caídas, golpes, rebotes y roturas de objetos sólidos
tipo: regla
etapa: genga
roles: [dibujante, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - requiere: objetos.contacto
  - se_relaciona_con: objetos.peso.reposo
  - se_relaciona_con: objetos.peso.aire
  - se_relaciona_con: objetos.material.duros
etiquetas: [caida, rebote, restitucion, golpe, rotura, fragmentos, abolladura, timing, peso, plastico, vidrio, metal, libro, almohada]
fuentes: [Lasseter 1987 pp. 36-37 §§2.1-2.2, Cross 1999 pp. 222-223, Wiser DGMD S-44 lección 1b, pruebas T47 T62 T78]
---

# Peso en movimiento: caídas, golpes, rebotes y roturas

Cuando algo cae, su peso y su material se leen en **cuánto tarda**, **cómo golpea**, **cuánto rebota** y **qué le queda después** (una abolladura, pedazos, un hundimiento). Esta ficha resume T47 (almohada, libro y hoja), T62 (tres vasos) y T78 (lo que cae del pupitre). El papel y la tela en el aire van en [[objetos.peso.aire]].

## El tiempo dice el peso

- **Fuente confirmada.** Lasseter (SIGGRAPH 1987, p. 37, §2.2 «Timing»): más que cualquier otro principio, **el timing define el peso**; un objeto pesado tarda más en arrancar, frenar o cambiar de dirección.
- [MEDIDO] Desde la misma altura de 420 mm (T47), **el libro tarda 0,31 s y la hoja 1,98 s**, unas seis veces más. Ruta: `proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/RESULTADO.md`.
- [CÁLCULO] Una caída libre de 420 mm dura unos 0,29 s (t = √(2h/g)); el libro del bucle va casi a esa velocidad. A 24 cuadros por segundo, 0,31 s son unos **7–8 cuadros**, es decir, unos **4 dibujos en dos**; la hoja ocupa unos **48 cuadros**.
- [CÁLCULO] En el pupitre (T78), el libro cae 0,39 s desde que deja el tablero. [MEDIDO] Toca el piso a 1,22 s, el cuaderno a 1,45 s y las hojas a 3,69 y 4,34 s. Ruta: `proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/pupitre/RESULTADO.md`.

## Cuánto rebota: la restitución

- **Fuente confirmada.** Rod Cross, «The bounce of a ball», *American Journal of Physics* 67(3), 1999, pp. 222–223: el coeficiente de restitución es la velocidad de salida entre la de llegada, y también la raíz de la altura del rebote entre la altura de caída (e = v₂/v₁ = √(h₂/h₁)). Una bola de plastilina **no rebota** y queda **deformada para siempre**: toda la energía se fue en deformarla.
- [CÁLCULO] Por eso cada rebote es más bajo que el anterior: la altura nueva es la anterior multiplicada por e².
- [MEDIDO] Tres vasos que caen 730 mm de la misma mesa (T62):

| Material | Primer rebote | Segundo rebote | Al final | Altura que conserva en cada rebote [CÁLCULO aproximado] |
|---|---:|---:|---|---|
| Plástico | 168,19 mm | 52,75 mm | Rueda 151 mm y gira 188,1° | ~23 % y luego ~31 % |
| Vidrio | Se rompe a 1,25 s | Cada pieza pierde altura por separado | Seis piezas; la que más sube llega a 51,27 mm | — |
| Metal | 35,33 mm | 6,53 mm | Abolladura de 10,53 mm | ~5 % y luego ~18 % |

Ruta: `proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/tres_vasos/RESULTADO.md`. Los coeficientes, el número de pedazos y la forma de la abolladura son [DECISIÓN DE DISEÑO] para que la diferencia se lea en línea. El cálculo de porcentajes toma 730 mm como altura de partida y es aproximado.

## Qué le queda al objeto después del golpe

- **Plástico (hueco y ligero):** conserva su forma, rebota alto y **rueda** al final.
- **Metal (dúctil):** rebotes cortos y una **abolladura localizada** que se queda. Coincide con Cross: la deformación permanente se come parte del rebote.
- **Vidrio (quebradizo):** se abre en **fragmentos**. [DECISIÓN DE DISEÑO] En T62 se simplificó a cinco pedazos de pared y una base.
- **Fuente del bucle (no la pude abrir).** Jason Wiser, *DGMD S-44 Introduction to 2D Animation* (Harvard), lección 1b, «More Notes» y ejercicio «Crash Boom Bang»: las piezas salen del **punto de choque** y se asientan **cada una con su propio tiempo**.
- **Libro (rígido y pesado):** baja casi recto, golpea por una esquina, rebote muy bajo con un pequeño giro y se asienta (T78). Sobre un cojín, lo hunde y **se queda ahí** (T47).
- **Cuaderno:** la tapa gira alrededor del lomo y queda abierta hasta 169° (T78).

## Lo blando que cae: la almohada

- [MEDIDO] La almohada **se ensancha contra el colchón**, aparecen **pliegues finos alrededor del golpe**, rebota unos **26 mm** y se asienta. El colchón baja hasta 45 mm y queda 11 mm hundido. La envolvente de la almohada **conserva su volumen** dentro del error numérico. Ruta: `proyectos/02_trazo_natural/nivel_12_peso_en_movimiento/RESULTADO.md`.
- **Fuente confirmada.** Lasseter (p. 36, §2.1): lo flexible se aplasta más y el volumen se mantiene.

## Para el agente

- SI el objeto es pesado ENTONCES caída rápida (pocos dibujos), golpe seco y casi sin rebote; deja una marca en lo que toca si es blando.
- SI el objeto es ligero y rígido (plástico) ENTONCES rebotes altos, cada uno más bajo que el anterior, y termina rodando o girando.
- SI el objeto es de metal ENTONCES rebotes cortos y una abolladura que se queda en el sitio del golpe.
- SI el objeto es de vidrio ENTONCES se rompe al tocar: los pedazos salen del punto de choque y cada uno cae, rebota y se detiene a su propio tiempo.
- SI el objeto es blando (almohada, cojín) ENTONCES se ensancha al tocar, salen pliegues finos alrededor y rebota poco; nunca pierde volumen.
- SI varios objetos caen juntos ENTONCES el más pesado llega primero y se asienta antes; el papel llega mucho después (ver [[objetos.peso.aire]]).
- SI calculas un rebote ENTONCES altura nueva = altura anterior × e², con e más alto para el plástico que para el metal. [CÁLCULO]

## Errores comunes

- Todos los objetos caen con el mismo tiempo y rebotan igual: no se distingue el material.
- Rebotes que no bajan (el segundo igual o más alto que el primero).
- Vidrio que rebota entero o metal que se rompe en pedazos.
- Pedazos de vidrio que se detienen todos en el mismo cuadro.
- Objeto duro que se aplasta al golpear, o almohada que no cambia de forma.
- Objetos que bajan del plano del piso en algún cuadro (ver [[objetos.contacto]]).

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| John Lasseter, «Principles of Traditional Animation Applied to 3D Computer Animation», *Computer Graphics* 21(4), 1987, pp. 36–37, §§2.1 y 2.2. https://www.cs.utexas.edu/~fussell/courses/cs384g-fall2011/projects/animator/lasseter.pdf#page=2 | Timing y peso; lo flexible se aplasta más | Confirmada el 2026-12-04 |
| Rod Cross, «The bounce of a ball», *Am. J. Phys.* 67(3), 1999, pp. 222–227, DOI 10.1119/1.19229. https://www.physics.sydney.edu.au/~cross/PUBLICATIONS/BallBounce.pdf#page=1 | Restitución (p. 222); plastilina deformada sin rebote (p. 223) | Confirmada el 2026-12-04 (leí el texto del PDF) |
| Jason Wiser, *DGMD S-44 Introduction to 2D Animation*, lección 1b. https://madwomb.com/tutorials/Intro2DAnimation_Harvard.html | Fragmentos desde el punto de choque | Solo del bucle (la página me devolvió error 403) |
| Prueba interna de la pelota, nivel 5. `proyectos/02_trazo_natural/nivel_5_movimiento/pelota_rebota/criterio.md` | Caída acelerada y golpe legible | Prueba propia, no fuente externa |

## Pendiente de verificar

- Reconocimiento del material en las tres caídas de vasos: **NO EJECUTADO**.
- Los coeficientes de rebote de cada material son de animación, no medidos en objetos reales [SIN VERIFICAR].
