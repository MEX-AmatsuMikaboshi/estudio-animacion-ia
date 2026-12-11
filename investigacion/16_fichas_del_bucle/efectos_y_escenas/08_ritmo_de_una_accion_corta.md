---
id: sb.accion_corta.ritmo
titulo: Ritmo de una acción corta - cuánto dura cada plano y cuándo sostener
tipo: regla
etapa: storyboard
roles: [storyboardista, director, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - parte_de: pipeline.storyboard
  - requiere: sb.accion_corta.planos
  - requiere: sb.notacion
  - se_relaciona_con: movimiento.exposicion
  - se_verifica_con: sb.checklist
etiquetas: [ritmo, montaje, duracion, plano, pausa, sostener, reposo, calma, Murch, regla de seis, pulido, cortos]
fuentes: [Murch In the Blink of an Eye 2.ª ed. ISBN 978-1-879505-62-9 p. 18, cortos T57 T58 T64 T68 T79]
---

# Ritmo de una acción corta: cuánto dura cada plano y cuándo sostener

El ritmo es **cuánto tiempo deja cada plano** para ver la acción y su resultado. En los cuatro cortos del estudio, los planos duran entre 1 y 5 segundos y el último **se sostiene quieto** para que se lea dónde terminó todo. Cómo partir la acción en planos va en [[sb.accion_corta.planos]]; la escritura del tiempo (`segundos + cuadros`) va en [[sb.notacion]].

## La regla de Murch como orden de prioridades

- **Fuente con página sin confirmar.** Walter Murch, *In the Blink of an Eye*, 2.ª ed., ISBN 978-1-879505-62-9 (libro e ISBN confirmados), p. 18, «The Rule of Six», según el bucle.
- [SIN VERIFICAR contra el libro] El bucle aplica las seis prioridades en este orden en el guion de «Mañana de viento»: **emoción** (el arco va de la quietud a la sorpresa y de vuelta a la calma), **historia** (cada corte sigue una consecuencia de la misma ráfaga), **ritmo** (el primer corte cae en medio del despegue, el del balón deja respirar el golpe, el cierre se queda en quietud), **mirada** (la vista viaja con la hoja, baja al balón y encuentra la flor), **plano de la pantalla** (el viento avanza hacia la derecha en todas las cámaras) y **espacio** (los objetos conservan su lugar y el tiempo sigue de un plano al otro). Ruta: `proyectos/02_trazo_natural/nivel_15_corto/manana_de_viento/GUION.md`.
- [DECISIÓN DE DISEÑO] En «Regreso de la escuela» la misma regla se usa para dar al **tren el cambio de ritmo más rápido** y reservar la **pausa más larga para el tendedero**. Ruta: `.../regreso_de_la_escuela/GUION.md`.

## Cuánto duraron los planos

[CÁLCULO] A partir de los dibujos o cuadros de cada plano (24 cuadros/s). Rutas: `medidas.json` de cada corto en `proyectos/02_trazo_natural/nivel_15_corto/`.

| Corto | Planos y duración | Total |
|---|---|---:|
| Tarde de lluvia (T57) | calle 3,25 s · alero 4,0 · recámara 2,5 · mecha 4,0 · vaso 4,5 · taza 4,5 | 22,75 s |
| Mañana de viento (T64) | parque 3,5 · hoja 3,0 · columpio 4,0 · banca 3,5 · margarita 4,5 · calma 4,0 | 22,5 s |
| Reacción en cadena (T68) | pasillo 3,5 · golpe 1,0 · vuelco 3,25 · hacia el refrigerador 4,5 · silencio 3,5 | 15,75 s |
| Regreso de la escuela (T79) | salón 1,75 · borrador 2,58 · estación 4,42 · tiendita 3,67 (con un corte interno) · tendedero 4,92 | 17,33 s |

- [CÁLCULO] El promedio por plano va de unos 2,9 s (T79) a 3,8 s (T57).
- [MEDIDO] El plano más corto (el golpe de T68, 1,0 s) tiene **11 dibujos distintos**: es el de más acción. Los planos de cierre tienen **un solo dibujo**: «calma» 96 cuadros (4 s) y «silencio» 84 cuadros (3,5 s). Rutas: `.../manana_de_viento/medidas.json` y `.../reaccion_en_cadena/medidas.json`.

## Pulir: acortar lo que ya se entendió

- [MEDIDO] En T58 el plano del alero pasó de **4,0 s a 2,83 s**; la entrada a la recámara se adelantó de 7,25 s a 6,08 s y el corto quedó en **21,58 s**. Los otros cinco planos no cambiaron (450 cuadros iguales). Ruta: `proyectos/02_trazo_natural/nivel_15_corto/tarde_de_lluvia/RESULTADO.md` y `pulido/medidas.json`.
- [DECISIÓN DE DISEÑO] El criterio fue dejar que el agua **se suelte del borde** y guíe la mirada a la ventana, y cortar ya. La comparación lado a lado mostró que la versión corta llega a la cortina mientras la otra **todavía sostiene el alero**.
- [DECISIÓN DE DISEÑO] En T79 se recortaron la **entrada y la espera final del tren** para concentrar el paso y la reacción del papel.

## Cuándo esperar antes de cortar

- [DECISIÓN DE DISEÑO] **Dejar terminar el gesto**: en «Tarde de lluvia» se deja terminar el humo antes de cambiar de habitación; en «Mañana de viento» se deja que el columpio **regrese una vez** antes de cambiar de foco.
- [DECISIÓN DE DISEÑO] **Dejar respirar el golpe**: tras el toque del balón con la banca hay una **pausa breve**; en «Reacción en cadena» se detiene la mirada un instante en la diferencia de peso entre la silla y el vaso.
- [DECISIÓN DE DISEÑO] **Sostener el final**: el último plano vuelve al encuadre general y se queda quieto para que se lea dónde quedó cada objeto (4 s en T64, 3,5 s en T68, casi 5 s en el tendedero de T79, hasta que la tela cede).
- Rutas: `GUION.md` de cada corto.

## Para el agente

- SI armas el montaje ENTONCES ordena las decisiones así: primero la emoción y la historia, luego el ritmo y la mirada, y al final la dirección en pantalla y el espacio; no sacrifiques una prioridad alta por una baja. [SIN VERIFICAR contra Murch]
- SI un plano es de pura acción rápida ENTONCES puede durar alrededor de 1 s, con muchos dibujos distintos.
- SI un plano presenta un lugar o un resultado ENTONCES dale de 3 a 5 s; el cierre puede ser un solo dibujo sostenido (ver [[movimiento.exposicion]]).
- SI la acción ya se entendió ENTONCES corta; no esperes a que el plano «se termine».
- SI un gesto todavía se está completando (humo, vaivén, rebote) ENTONCES deja que termine antes de cambiar de lugar o de foco.
- SI después de un golpe viene otro plano ENTONCES deja una pausa breve para que se registre el golpe.
- SI hay un momento más rápido que el resto (un tren, un golpe) ENTONCES recorta lo que lo rodea para que contraste, y reserva la pausa más larga para el final.

## Errores comunes

- Todos los planos duran lo mismo: el corto se siente plano.
- Cortar antes de que termine el gesto (humo, rebote) o mucho después de que se entendió.
- Cerrar con movimiento en vez de un reposo que deje leer el resultado.
- Alargar la entrada de lo rápido hasta que deja de sentirse rápido.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| Walter Murch, *In the Blink of an Eye*, 2.ª ed., Silman-James Press, ISBN 978-1-879505-62-9, p. 18 «The Rule of Six». https://www.silmanjamespress.com/shop/filmmaking-directing/in-the-blink-of-an-eye2nd-edition/ | Prioridades al decidir un corte | Libro e ISBN confirmados el 2026-12-04; la p. 18 y la lista de prioridades no las pude confirmar en el libro |
| Walter Murch, video «A practical approach to the six rules of film editing». https://www.youtube.com/watch?v=9-6-7bCBlLU | Murch explica sus seis reglas | Título confirmado el 2026-12-04; no vi el video ni tengo el minuto |

## Pendiente de verificar

- Confirmar la p. 18 y el orden exacto de las seis prioridades en un ejemplar legal de Murch.
- Todas las duraciones son [DECISIÓN DE DISEÑO] del bucle, medidas después. El usuario todavía no ha dicho si el ritmo de los cortos se siente bien.
- Falta una fuente de anime sobre duración de planos en escenas sin diálogo.
