---
id: objetos.contacto
titulo: Contacto y apoyos - cada cosa toca lo que la sostiene y nada atraviesa nada
tipo: regla
etapa: genga
roles: [dibujante, revisor]
nivel: fundamento
estado: borrador
relaciones:
  - se_relaciona_con: objetos.peso.reposo
  - se_relaciona_con: objetos.peso.caida
  - se_relaciona_con: objetos.peso.aire
  - se_relaciona_con: objetos.material.telas
etiquetas: [contacto, apoyo, holgura, penetracion, cruce, friccion, empuje, cajon, mantel, alfombra, cama, revision]
fuentes: [OpenStax University Physics vol. 1 §6.2, Lasseter 1987 pp. 36-37, Hampton video, The Met 38.37.237, Provot 1995 pp. 147-154, Muller et al. 2007 §§3.4 y 4, IKEA MALM, pruebas T45 T46 T49 T52 T61 T75 T78]
---

# Contacto y apoyos: cada cosa toca lo que la sostiene y nada atraviesa nada

Para que un objeto se vea con peso tiene que **apoyarse** en algo. Y para que la escena sea creíble, **ninguna cosa puede meterse dentro de otra**: ni la tela en la silla, ni el libro en el cajón, ni la tela en sí misma. Esta ficha resume cómo lo resolvió y lo comprobó el bucle nocturno en todas sus pruebas de materiales, peso e interacciones. Es la base de [[objetos.peso.reposo]], [[objetos.peso.caida]] y [[objetos.peso.aire]].

## Las tres reglas del contacto

1. **Apoyo:** todo objeto en reposo toca una superficie que lo sostiene (piso, tablero, colchón, barra, pinza). [DECISIÓN DE DISEÑO]
2. **Nada atraviesa nada:** ninguna cara de un objeto entra en otro sólido, y una tela no se cruza consigo misma. [DECISIÓN DE DISEÑO]
3. **Lo blando cede, lo duro no:** en el contacto, la parte flexible cambia de forma y la rígida conserva la suya. **Fuente confirmada:** Lasseter, SIGGRAPH 1987, p. 36, §2.1.

## Cómo lo comprueba el bucle (para copiar en pruebas nuevas)

[DECISIÓN DE DISEÑO] Procedimiento que usó el bucle; los números son [MEDIDO] en sus pruebas.

| Comprobación | Cómo | Valor que pasó |
|---|---|---|
| Caras dentro de un sólido | Recortar cada cara de la tela contra planos que envuelven cada sólido | 0 caras (T45, T46, T49) |
| Cruces de la tela consigo misma | Comparar pares de caras candidatas | 0 cruces (T45: 6 282 pares revisados en la tela fina) |
| Holgura mínima tela–sólido | Muestras dentro de cada triángulo | 1,20 mm (T45, T49); 2,0 mm tela–cuerda (T75) |
| Error de apoyo | Distancia entre la base del objeto y la superficie | 0 mm a la precisión de la medida (T45, T61, T69) |
| En movimiento | Muestrear a 240 Hz más las poses clave | 0 penetraciones (T47: 670, 775 y 869 instantes; T62: 2 950; T78: 1 350) |

Rutas: `proyectos/02_trazo_natural/nivel_11_materiales/RESULTADO.md`, `.../nivel_11_materiales/telas_2/RESULTADO.md`, `.../nivel_12_peso_en_movimiento/RESULTADO.md`, `.../tres_vasos/RESULTADO.md`, `.../pupitre/RESULTADO.md`.

- **Fuentes del bucle (no las abrí)** para la simulación ligera de tela: Provot (Graphics Interface 1995, pp. 147–154), red de masas con control del estiramiento; Müller, Heidelberger, Hennix y Ratcliff (*Position Based Dynamics*, 2007, §§3.4 y 4), corregir posiciones para conservar distancias y responder a choques.

## Encajes: lo que va dentro de otra cosa

[MEDIDO] Holguras elegidas y medidas en T45 (`proyectos/02_trazo_natural/nivel_11_materiales/RESULTADO.md`):

- El colchón **entra 28 mm** entre los lados de la base, deja **7 mm** a cada costado y **5,04 mm** a los pies.
- El cajón cerrado queda con el frente **metido 2 mm**; la cubierta del buró alinea con sus costados (error 0 mm).
- Cobija y colchón conservan al menos **4 mm** de separación vertical, el espesor elegido para el paño (T52).
- **Fuente del bucle (no la abrí).** IKEA, base MALM: laterales ajustables para colchones de distinto grosor. Las holguras son decisiones del dibujo.

## Empujar: el que empuja manda, lo blando se recoge

- [MEDIDO] **Silla contra mantel (T52):** el respaldo toca la tela en hasta **52 puntos a la vez**; la tela retrocede **151,7 mm** y el dobladillo **sube 54,7 mm** entre los postes. Cuando la silla se retira, a los 2,38 s todavía quedan **44,7 mm** de deformación: **la tela tarda en soltar la forma**. Al final vuelve a su pose (0 mm de diferencia). Ruta: `proyectos/02_trazo_natural/nivel_13_interacciones/RESULTADO.md`.
- [MEDIDO] **Mesa contra alfombra (T61):** la mesa avanza 412 mm; la alfombra forma una **cresta** de 108,70 mm que cede un poco al parar la mesa y **queda levantada** a 87,17 mm. Ruta: `proyectos/02_trazo_natural/nivel_13_interacciones/sala/RESULTADO.md`.
- **Dibujo humano confirmado como obra.** The Met, 38.37.237: según el bucle, junto a cada atadura hay **varios quiebres cortos y juntos** y los pliegues largos quedan a los lados. En el mantel, el poste del respaldo concentra tres quiebres parecidos.
- **Fuente parcialmente confirmada.** Hampton, *The First Steps to Drawing Clothes RIGHT* (09:45 y 14:58 según el bucle): distingue la tela estirada de la que se recoge al encontrar una superficie. Solo confirmé el título del video.

## Deslizar: lo ligero y redondo se corre más

- **Fuente confirmada.** OpenStax, *University Physics*, vol. 1, §6.2, ecuaciones 6.1 y 6.2: la fricción estática retiene un objeto hasta un máximo (μₛN); al deslizarse, la fricción cinética (μₖN) se opone al movimiento.
- [MEDIDO] **Cajón del buró (T52):** se abre 235 mm. Dentro, el libro se corre **39,0 mm**, el celular **14,3 mm** y la pluma **97,5 mm**; los tres quedan quietos a más tardar a **1,61 s** y nunca se acercan a menos de **18,2 mm** entre sí. Los coeficientes son [DECISIÓN DE DISEÑO]. Ruta: `proyectos/02_trazo_natural/nivel_13_interacciones/RESULTADO.md`.
- [MEDIDO] **Periódico contra el bote (T63):** el contacto corta el avance y deja solo un deslizamiento hacia abajo de 139,4 mm.

## Marcas del contacto en lo blando

- [MEDIDO] **Libro sobre la cama (T52):** se abre un **grupo de pliegues alrededor** y queda una **depresión junto a sus cantos** (32 mm al final). **Celular:** solo **dos marcas cortas** en el colchón (7 mm al final). Ruta: `proyectos/02_trazo_natural/nivel_13_interacciones/RESULTADO.md`.
- [MEDIDO] **Mantel sobre el servicio (T46):** la tela toca las piezas en 596 puntos de las huellas de apoyo. Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/lugares/RESULTADO.md`.
- [MEDIDO] **Tendedero (T75):** los seis puntos sujetos por pinzas no se movieron (0 mm) y entre prendas quedaron al menos 82,0 mm.

## Para el agente

- SI dibujas un objeto en reposo ENTONCES su base toca la superficie: ni flota ni se hunde en algo duro.
- SI una tela toca un sólido ENTONCES ninguna parte de la tela entra en el sólido y la tela no se cruza consigo misma; deja una holgura visible mínima.
- SI algo va dentro de otra cosa (colchón en la base, cajón en el buró) ENTONCES deja una holgura pequeña y pareja a los lados y un frente apenas metido.
- SI un objeto duro empuja una tela ENTONCES la tela se recoge en quiebres cortos junto al punto de empuje, pliegues más largos a los lados, y tarda un poco en volver cuando el empuje se va.
- SI empujas una alfombra ENTONCES se forma una cresta que cede un poco al parar y puede quedarse levantada.
- SI se mueve un cajón con cosas dentro ENTONCES lo ligero y redondo (pluma) se corre más que lo pesado y plano (libro); todos se detienen pronto.
- SI algo se mueve ENTONCES revisa el contacto en muchos instantes, no solo en las poses clave.

## Lista de comprobación para el Revisor

- [ ] Cada objeto en reposo tiene un apoyo visible.
- [ ] Ninguna tela atraviesa un sólido ni se cruza consigo misma.
- [ ] Ningún objeto baja del plano del piso en ningún cuadro.
- [ ] Los encajes tienen holgura pareja (colchón, cajón).
- [ ] Lo blando cede bajo lo duro; lo duro no cambia de forma.
- [ ] La tela empujada vuelve con retraso, no al instante.

## Errores comunes

- Las primeras pruebas de T45 tuvieron **caras que cortaban sólidos y pliegues que se atravesaban** entre sí; se corrigió con una guía horizontal y un ajuste de tensión. [MEDIDO]
- La primera pose del mantel de T46 tuvo **nueve cruces propios y ocho triángulos dentro de la taza** delantera; se dio espacio a la caída alrededor de las esquinas. [MEDIDO] Ruta: `proyectos/02_trazo_natural/nivel_11_materiales/lugares/RESULTADO.md`.
- Comprobar solo la pose final: en el movimiento puede haber cruces entre poses.
- Holgura cero entre colchón y base: se ve como una sola pieza.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| OpenStax, *University Physics*, vol. 1, §6.2, ec. 6.1–6.2. https://openstax.org/books/university-physics-volume-1/pages/6-2-friction | Fricción estática y cinética | Confirmada el 2026-12-04 |
| John Lasseter, SIGGRAPH 1987, pp. 36–37, §§2.1 y 2.2. https://www.cs.utexas.edu/~fussell/courses/cs384g-fall2011/projects/animator/lasseter.pdf#page=2 | Lo flexible cede más; el espaciado comunica el peso | Confirmada el 2026-12-04 |
| Steven Michael Hampton, *The First Steps to Drawing Clothes RIGHT*, 09:45 y 14:58. https://www.youtube.com/watch?v=VbeYtJ4bUu4&t=585s | Tela estirada contra tela recogida | Parcial: solo confirmé el título |
| Proko, notas públicas de «Z Folds and Flag Folds». https://www.proko.com/course-lesson/z-folds-and-flag-folds#comments | Pliegues | Solo del bucle |
| The Met, 38.37.237. https://www.metmuseum.org/art/collection/search/386998 | Quiebres junto a las ataduras | Confirmada el 2026-12-04 como obra de dominio público; descripción del bucle |
| Xavier Provot, Graphics Interface 1995, pp. 147–154. https://graphicsinterface.org/proceedings/gi1995/gi1995-17/ | Red de masas para tela | Solo del bucle |
| Müller, Heidelberger, Hennix y Ratcliff, *Position Based Dynamics*, §§3.4 y 4. https://www.cs.toronto.edu/~jacobson/seminar/mueller-et-al-2007.pdf#page=6 | Corregir posiciones y choques | Solo del bucle |
| IKEA, ficha MALM y montaje pp. 17–19 | Laterales ajustables de la base | Solo del bucle |

## Pendiente de verificar

- La comprobación de cruces en movimiento de las telas se hizo en poses asentadas en T45, T46 y T49 (fotogramas fijos); en T47 y T75 sí se muestreó el movimiento.
- Evaluación del usuario de T52: pendiente.
