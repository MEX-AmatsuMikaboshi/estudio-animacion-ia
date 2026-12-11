---
id: movimiento.objetos_en_escena
titulo: Objetos que se mueven en una escena - rodar, deslizarse, abrirse y empujar
tipo: regla
etapa: genga
roles: [dibujante, revisor]
nivel: intermedio
estado: borrador
relaciones:
  - requiere: objetos.peso.caida
  - requiere: objetos.contacto
  - se_relaciona_con: sb.accion_corta.planos
  - se_relaciona_con: movimiento.exposicion
etiquetas: [rodar, rodadura, balon, lata, guarnicion, escalon, deslizar, friccion, taza, plato, puerta, refrigerador, anticipacion, asentamiento, reaccion en cadena, empujar]
fuentes: [OpenStax University Physics 1 §11.1 §6.2 §4.3, NOM-004-SEDATU-2023 apartado 8.1.1 y tabla 38, pruebas T39 T40 T44 T51 T68 T71 T74]
---

# Objetos que se mueven en una escena: rodar, deslizarse, abrirse y empujar

En una escena real los objetos **ruedan, resbalan, se abren y se empujan entre sí**. Cada forma de moverse tiene una señal que el público lee: lo que gira, lo que se inclina, lo que frena, lo que rebota. Esta ficha resume la calle con balón (T44), la taza que se desliza (T40), el refrigerador (T39), la lata de la tiendita (T74), el parque (T51), el borrador (T71) y la reacción en cadena (T68). Las caídas y rebotes de objetos sueltos van en [[objetos.peso.caida]] y los apoyos en [[objetos.contacto]].

## Rodar sin resbalar: lo que avanza es lo que gira

- **Fuente confirmada.** OpenStax, *University Physics*, vol. 1, §11.1 «Rolling Motion»: al rodar sin resbalar, la distancia que avanza el centro es igual al **radio por el ángulo girado** (d = R·θ) y la velocidad, al radio por la velocidad de giro (v = R·ω). Si resbala, esas igualdades dejan de valer y entra la fricción cinética.
- [MEDIDO] El balón de T44 avanza **2,52 m** y gira **3,65 vueltas**. Ruta: `proyectos/02_trazo_natural/nivel_10_escenas/calle_balon/RESULTADO.md`.
- [CÁLCULO] Con 220,4 mm de diámetro, 3,65 vueltas son unos 2,53 m: cuadra con lo que avanza.
- [MEDIDO] Las **costuras cambian** mientras rueda y **quedan quietas** al final; unas **rayas rasantes** marcan el piso debajo. En la lata (T74) la **anilla cambia de orientación** al caer y al rodar. En el balón del parque (T51), el dibujo de los paneles cambia antes de parar. Rutas: `calle_balon/RESULTADO.md`, `nivel_10_escenas/tiendita/RESULTADO.md`, `nivel_15_corto/manana_de_viento/RESULTADO.md`.

## Bajar un escalón: rodar por el canto, volar y rebotar

- **Fuente del bucle (no la abrí).** OpenStax, *University Physics*, vol. 1, §4.3 «Projectile Motion» para la parábola, y NOM-004-SEDATU-2023, apartado 8.1.1 y tabla 38, para los rangos de ancho de banqueta y altura de guarnición.
- [CÁLCULO] El centro del balón gira alrededor del canto; se **separa** cuando la gravedad ya no alcanza para mantenerlo en la curva y sigue una **parábola**. Ruta: `calle_balon/criterio.md`.
- [MEDIDO] Empieza a bajar por el canto a 1,240 s, se separa a 1,277 s y golpea el arroyo a 1,417 s. Los rebotes suben **43,62 mm** y **12,72 mm**; se asienta a 1,708 s y se detiene a 2,870 s. La guarnición es de 150 mm.
- [CÁLCULO] √(12,72/43,62) ≈ 0,54: es la restitución elegida (0,54) [DECISIÓN DE DISEÑO]. En la lata de T74, con rebotes de 76 y 16 mm, sale ≈ 0,46.

## Caer de un mueble y rodar hasta topar

- [MEDIDO] La lata deja el anaquel a 1,03 s, cae **734,64 mm**, rebota **76 mm** y **16 mm**, rueda **218,4 mm** por el piso y se detiene a 2,79 s contra el costado del mostrador. Ruta: `proyectos/02_trazo_natural/nivel_10_escenas/tiendita/medidas.json`.
- [MEDIDO] El borrador del salón se **desliza**, **vuelca** sobre el borde de la repisa, **gira** en el aire, toca el piso a 1,233 s, rebota 66,6 mm (restitución 0,25), se desliza unos centímetros y queda apoyado. Ruta: `proyectos/02_trazo_natural/nivel_14_efectos/gis/RESULTADO.md`.

## Deslizarse con fricción: arranca, frena parejo y se inclina al cambiar de apoyo

- [MEDIDO] La taza de T40 recibe un empuje fuera de cuadro, llega a **0,70 m/s** a los 0,75 s, toca el bisel del plato a 1,123 s y se detiene a 1,801 s, tras **480,28 mm**. Frena con 0,539 m/s² en la madera y 0,735 m/s² en el plato. Ruta: `proyectos/02_trazo_natural/nivel_10_escenas/taza_plato/RESULTADO.md`.
- [CÁLCULO] Esos frenados son el coeficiente por la gravedad: 0,055 × 9,81 ≈ 0,54 y 0,075 × 9,81 ≈ 0,74 m/s². Los coeficientes son [DECISIÓN DE DISEÑO] para el ritmo, no de una taza real.
- [MEDIDO] La taza **se inclina levemente** al pasar de la madera al plato y termina con toda la base en la zona plana (23,94 mm de margen). La **sombra de contacto** acompaña cada cambio de apoyo. Codex anotó que la inclinación es discreta desde esa cámara.

## Abrirse: anticipar, acelerar, frenar y asentarse

- [MEDIDO] La puerta del refrigerador (T39) hace primero un **movimiento previo** de hasta 1,60° con un pequeño retorno. En la apertura avanza **0,25° por dibujo** al salir, **9,92°** en el centro y **0,25°** al frenar; llega a 76°, **retrocede 1,8°** y se asienta. La taza de dentro aparece a partir de 38,45° de apertura. Ruta: `proyectos/02_trazo_natural/nivel_10_escenas/cocina_refri/RESULTADO.md`.
- [DECISIÓN DE DISEÑO] Los valores siguen la pauta de anticipación y frenado del nivel 5 (`nivel_5_movimiento/pelota_rebota/criterio.md`); no tienen fuente externa propia.

## Empujar a otro: quién empuja a quién

[MEDIDO] Reacción en cadena (T68). Ruta: `proyectos/02_trazo_natural/nivel_15_corto/reaccion_en_cadena/RESULTADO.md`.

| Contacto | Momento | Qué pasa después |
|---|---:|---|
| Balón con la pata de la silla | 4,00 s | El balón **retrocede 84 mm**; la silla empieza a deslizarse |
| Pata de la silla con el vaso | 4,50 s | La silla avanza 170 mm en total; el vaso vuelca |
| Vaso con el piso | 5,18 s | Rebote bajo de 30,6 mm; luego rueda |
| Vaso con el refrigerador | 11,50 s | El vaso **retrocede 19 mm** y queda quieto |

- [DECISIÓN DE DISEÑO] Los empujes se animaron a mano con curvas de velocidad; el salto del vaso es una parábola. **Fuerzas, fricción y deformación quedaron fuera** de esta versión: la prueba solo mide dónde y cuándo hay contacto.
- [DECISIÓN DE DISEÑO] En el parque (T51), en cambio, el balón golpea la pata de la banca **sin rebote** y se queda: es una elección de ritmo del plano.

## Para el agente

- SI algo rueda ENTONCES su marca (costura, anilla, panel) gira lo que avanza: d = R·θ. Si gira de más o de menos, se ve que resbala.
- SI algo rueda y se detiene ENTONCES la marca queda quieta en la misma pose los dibujos finales.
- SI un objeto baja un escalón rodando ENTONCES rueda por el canto, se separa, vuela en parábola y rebota cada vez más bajo.
- SI algo se desliza ENTONCES arranca con un empuje, frena de forma pareja, se inclina si cambia de superficie y su sombra de contacto lo sigue.
- SI se abre una puerta o tapa ENTONCES haz un movimiento previo pequeño, sal lento, acelera, frena, pásate un poco y vuelve a asentarte.
- SI un objeto empuja a otro ENTONCES el que golpea retrocede un poco (si es ligero) y el golpeado arranca en ese mismo dibujo; deja ver con la cámara quién empuja a quién.
- SI quieres un golpe seco ENTONCES sin rebote y con una pausa después; SI quieres uno vivo ENTONCES con un retroceso corto.

## Errores comunes

- Balón o lata que se desliza sin girar, o cuya marca gira hacia el lado contrario.
- Rebotes que no bajan, o el objeto sigue rodando sin frenar.
- Taza que se desliza a velocidad constante y se para en seco.
- Puerta que abre a velocidad pareja, sin salir lento ni frenar.
- El objeto golpeado empieza a moverse antes del contacto o varios dibujos después.
- Objetos que atraviesan el piso o el mueble en algún dibujo (ver [[objetos.contacto]]).
- Tinta demasiado perfecta en lo que rueda: [MEDIDO] en T44 la tinta cierra sus elipses con 0 % de hueco y los bocetos humanos de OpenSketch con 3,61 %; se ve más regular que un dibujo a mano (muestra pequeña).

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| OpenStax, *University Physics*, vol. 1, §11.1 «Rolling Motion». https://openstax.org/books/university-physics-volume-1/pages/11-1-rolling-motion | d = R·θ y v = R·ω al rodar sin resbalar | Confirmada el 2026-12-04 |
| OpenStax, *University Physics*, vol. 1, §4.3 «Projectile Motion». https://openstax.org/books/university-physics-volume-1/pages/4-3-projectile-motion | Parábola al dejar el canto | Solo del bucle |
| NOM-004-SEDATU-2023, apartado 8.1.1 y tabla 38. https://www.diariooficial.gob.mx/normasOficiales/9421/sedatu/sedatu.html | Rangos de banqueta y guarnición | Solo del bucle |
| OpenSketch (Inria). https://repo-sam.inria.fr/d3/OpenSketch/ | Contornos humanos para comparar la tinta | Solo del bucle |

## Pendiente de verificar

- Nadie ha juzgado si estos movimientos se leen naturales: en T40 y T44 la naturalidad del movimiento quedó **NO EJECUTADA**.
- Restituciones, coeficientes de fricción y ángulos de la puerta son [DECISIÓN DE DISEÑO]; no están calibrados con objetos reales.
- Falta una fuente de animación (no de física) para la anticipación y el asentamiento de puertas y tapas.
