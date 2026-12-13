# La casa: qué objetos tenemos y cuáles faltan

Inventario por cuarto (encargo 43, 2026-12-12). Parte de la tabla del paso 2 de `ENFOQUE.md` y la pone al día con lo que se dibujó con la regla nueva (`docs/COMO_DIBUJAMOS.md`).

- **Regla nueva**: objetos de los encargos 32 a 42, cada uno con hoja de 16 vistas, vuelta y ficha en este catálogo. Todos **esperan el visto bueno del usuario**.
- **Solo en el catálogo viejo**: los 68 de `catalogo_objetos/`, dibujados antes del 2026-12-11. No se borran; cada uno se cambia cuando el usuario apruebe su versión nueva.
- **En el cuarto, sin hoja propia**: piezas que ya existen en el código de una escena, pero que no se dibujaron como objeto suelto. Son las más fáciles de pasar al catálogo.
- **Falta**: lo que el `ENFOQUE.md` puso como ejemplo de lo que falta y todavía no existe en ninguna parte.

Total con la regla nueva: **55 objetos** (37 de Astra y 18 de Claude) en los 9 lugares. Las diez piezas del patio (encargo 42) se agregaron el mismo día. Astra está dibujando las cosas chicas de la cocina que faltan y la plancha con su burro (encargo 44).

| Cuarto | Con la regla nueva | Solo en el catálogo viejo | En el cuarto, sin hoja propia | Falta |
|---|---|---|---|---|
| [Cuarto de la mamá](recamara/INDICE.md) | 4: cama, buró, ropero, cómoda con espejo (Astra) | lámpara de buró, foco, bolsa de cuero, celular | lámpara de barro, cortina con lazo, ventana, planta, tapete, pantuflas (`prueba_astra_recamara/rincon.py`); perfume y cepillo (sobre la cómoda) | ganchos sueltos, peine |
| [Cuarto del hijo](cuarto_hijo/INDICE.md) | 8: cama individual, escritorio, silla, mochila, librero, balón, camioneta, trompo (Claude) | lonchera, estuche de lápices (el estuche sí va sobre el escritorio nuevo) | cortinas, ventana, puerta, horario, dibujo del niño, banderín, repisita, perchero (`prueba_claude_cuarto/cuarto_hijo.py`) | peluche, cesto de ropa sucia |
| [Sala](sala/INDICE.md) | 4: sofá, mesa de centro, mueble con tele, planta grande (Claude) | alfombra, libro | tapete, ventana, cortina, calendario, reconocimiento enmarcado (`prueba_claude_casa/cuarto.py`) | librero, lámpara de pie |
| [Comedor](comedor/INDICE.md) | 7: mesa con mantel (Astra), mesa de patas torneadas (Claude), silla de tres barrotes, trastero, jarra, frutero, taza con plato (Astra) | silla, silla de barrotes, silla de respaldo alto, florero, vela | maceta, cortinas, ventana, lámpara, reloj y dibujo del hijo (`prueba_astra_comedor/casa.py`); dos versiones nuevas de cortina esperan que el usuario elija (H-022, `prueba_comedor_cortinas/`) | servilletero suelto (la mesa de Claude lo trae encima), florero nuevo |
| [Cocina](cocina/INDICE.md) | 7: refrigerador y silla de listones (Astra); estufa, mueble con tarja, alacena, garrafón, mesa chica (Claude) | fregadero, plato, cuchara, tenedor, vaso, tarro, botella, botella de vidrio, lata, botella PET, taza, jarro, taza de té, vaso térmico, taza en "D", taza de labio grueso, taburete | olla, comal, escurridor con platos, chiquihuite, salero, colgador de utensilios, reloj, calendario, azulejo (encima de la estufa, el mueble y la mesa, o en `prueba_claude_cuarto/cocina.py`) | sartén, cuchillo, tabla de picar, licuadora, microondas |
| [Baño](bano/INDICE.md) | 4: excusado, lavabo con espejo, regadera con cortina, toalla (Astra) | cepillo de dientes, pasta de dientes (los cepillos y el jabón sí van en el lavabo nuevo) | tapete, papel de baño, ventana, azulejo (`prueba_astra_bano/casa.py`) | bote de basura del baño, botiquín |
| [Lavandería](lavanderia/INDICE.md) | 6: lavadora, lavadero, tendedero con ropa, cubeta, escoba, canasta (Astra) | cesta de ropa, canasta de mimbre | maceta, ventana (`prueba_astra_lavanderia/cuarto.py`); pinzas (en el tendedero) | plancha y burro, trapeador |
| [Bodega](bodega/INDICE.md) | 5: bicicleta, anaquel, caja de cartón, escalera de tijera, caja de herramientas (Astra) | (ninguno más) | balón, papalote, manguera, maceta, macetones, botas, sombrero (`prueba_astra_bodega/familia.py`) | — de la lista del ENFOQUE ya no falta nada |
| [Entrada y patio](entrada_patio/INDICE.md) | 10: puerta, hule, malamadre, nopal, manguera, mesita, silla plegable, tapete, bote de basura, patín del diablo (Astra) | ninguno más (la puerta, la mesita y el bote ya tienen versión nueva) | reja, ventana con herrería, alero, farol, aviones de papel, cuaderno con la tarea (`prueba_astra_patio/patio.py` y `familia.py`); la enredadera falla y no conviene pasarla | llaves |

## Cómo se leyó esta tabla

- La columna del catálogo viejo copia la tabla del `ENFOQUE.md` y quita lo que ya tiene versión nueva: la cama, el buró y el ropero del cuarto de la mamá; la mochila y el balón del hijo; el sofá y la mesa de centro de la sala; la mesa del comedor; la estufa y el refrigerador de la cocina; el lavabo del baño; la lavadora de la lavandería; la caja de cartón y el anaquel de la bodega.
- El fregadero viejo y el mueble con tarja nuevo cumplen lo mismo, pero son objetos distintos: el usuario decide si el nuevo lo sustituye. Lo mismo pasa con la cesta de ropa vieja y la canasta nueva.
- "En el cuarto, sin hoja propia" sale de los nombres de las funciones de cada escena. No se comprobó que cada una se pueda dibujar sola [SIN VERIFICAR]: algunas están hechas para verse solo desde la cámara del cuarto.
- "Falta" es [PROPUESTA DE CLAUDE] a partir de los ejemplos del `ENFOQUE.md`; el usuario decide qué sigue.
- Los 16 objetos del catálogo viejo que no son de la casa (escuela, parque, calle, estación, tiendita y oficina) esperan el paso 3.
