# Encargo 36: la sala corregida y la cocina (Claude Opus 5.5)

2026-12-12, de 01:40 a 02:25 según el reloj de la máquina (tope: 3 h; la parte 1 quedó lista antes de las 02:00). Sólo procesador (un núcleo, a veces dos), sin Ollama, sin agentes, sin paquetes nuevos, sin commits. Todo está en esta carpeta.

## Qué se hizo

**Parte 1, la sala** (`sala/sala_1.png`, `sala/sala_2.png`, `sala/antes_despues.png`). Los cinco puntos del director:
1. **Planta:** cortes más abiertos hacia la orilla, de largo distinto y con inicio redondo; tinta de la hoja más fina que la del sofá (1.7 contra 2.35); unas hojas miran al cuarto y dos son hojas jóvenes, enteras o con un solo corte. Ya no hay puntitos ni rayas negras.
2. **Cobija:** tres pliegues de distinto ancho que nacen en el canto del brazo y se abren y ahondan hacia abajo; la orilla de abajo ondula en curvas en S; sin el pico junto a la pata (era la tapa de la malla y la esquina que colgaba).
3. **Cojines del respaldo:** cada uno con su causa: el de en medio tiene un hueco corrido a la izquierda y la orilla de arriba doblada (lo empujan desde el asiento usado); el de la derecha está ladeado hacia el brazo con su esquina aplastada y una arruga en diagonal.
4. **Cámara 2:** más lejos (x de 2.75 a 3.7 m) y más cerrada: la tele ya no se estira.
5. **Cosas chicas:** foto de familia en el portarretratos (dos siluetas y el mar, sin caras), taza con el asa de perfil y el control de la tele en la mesa.

**Parte 2, la cocina** (`cocina/cocina_1.png`, `cocina/cocina_2.png`, 1920 × 1080, el mismo modelo en las dos). Cocina chica de todos los días: se hicieron frijoles (olla de peltre con la tapa movida y la cuchara de palo encima) y se están calentando tortillas (comal con una tortilla y el tortillero esperando en la mesa); las dos perillas de esos quemadores están giradas. Alguien lavó (escurridor con dos platos, un vaso boca abajo y una olla chica; esponja en la tarja) y quedó a medias una taza con su cuchara en la tarja. El trapo cuelga del jalador del horno. La silla de atrás quedó jalada hacia la estufa.

- **Estufa** (`cocina/estufa/`), rehecha: lámina con dobleces de radio chico, tapa de vidrio hecha sólo de cantos y reflejos (en el cuarto se ve el azulejo a través), parrillas de alambrón finas, cinco perillas con ceja, trapo con pliegues de distinto largo.
- **Mueble con tarja y alacena** (`cocina/mueble_tarja/`, `cocina/alacena/`): cubierta postformada con su canto redondo y tapas en los extremos, tarja de acero de sobreponer, llave de cuello alto, escurridor; una puerta de abajo se venció de la bisagra (no cierra y su luz de arriba es más ancha) y una de la alacena quedó entreabierta.
- **Garrafón** (`cocina/garrafon/`) acostado en su base de varilla, con llave, anillos, un reflejo y la raya del agua; junto a él una loseta cuarteada (se cayó al cambiarlo).
- **Refrigerador de Astra, tal cual:** copié su código sin cambiar un carácter (`refri_astra.py`, lo hace `copiar_refri.py`). Convive con lo mío: mismo piso, mismo grueso de contorno.
- **Mesa chica con hule** (`cocina/mesa_cocina/`) y **dos sillas de Astra** copiadas igual (`silla_astra.py`).
- Piso de loseta de 40 cm con juntas que no son reglas, una despostillada y una cuarteada; azulejo sólo detrás de la estufa; ventana chica en la pared derecha.

**Estufa antes y después** (`antes_despues_estufa.png`): catálogo, encargo 34 y ahora, los tres con el mismo ángulo (giro 25°, cámara 14° arriba). La vista de ahora sola está en `cocina/estufa/angulo_catalogo.png`.

## Cómo se genera

```
python -I proyectos/02_trazo_natural/prueba_claude_casa/generar.py
python -I proyectos/02_trazo_natural/prueba_claude_casa/generar.py --repetir
```

Los modelos están separados de las escenas: `sofa.py`, `mesa.py`, `mueble_tv.py`, `planta.py`, `estufa.py`, `tarja.py`, `garrafon.py`, `mesa_cocina.py`, `refri_astra.py`, `silla_astra.py`; `cuarto.py` (sala) y `cocina.py` sólo acomodan y ponen cámaras. La pluma es la de Astra (`tinta.py`, con los tres cambios marcados del encargo 35). Las pasadas y lo que se vio falso en cada una están en `REVISION.md`; el criterio, escrito antes de dibujar, en `CRITERIO.md`.

## Lo que sigue sin convencerme

- **Planta en la cámara 2:** mejoró, pero las hojas que se ven de canto todavía tienen algo de peine.
- **Garrafón:** se entiende, pero visto de cerca el plástico se parece a la lámina; falta que se sienta más ligero y transparente con sólo línea.
- **Tortillero y salero:** se leen como "traste con tapa" y "vaso"; no son inconfundibles.
- **La loseta** es más pareja que la de una cocina real; sólo dos losetas cuentan algo.
- **Telas:** la cobija ya cae, pero sigue abajo de la cobija de la cama de Astra.
- Todo es dibujo fijo: no se probó que la línea no brinque al mover la cámara.

## Fuentes

- Estufa de 76 cm y 4 quemadores: https://www.liverpool.com.mx/tienda/pdp/estufa-de-piso-a-gas-natural-lp-professional-76-cm-spr30uggx-de-4-quemadores/1133407835 ; cubierta de vidrio templado: https://www.liverpool.com.mx/tienda/pdp/estufa-empotrable-a-gas-lp-76-cm-wer2000b-de-6-quemadores/1142347624 (sólo se miraron).
- Boca de 55 mm del garrafón de 20 L: https://www.petainer.com/es/pet-plastic-water-coolers/20lt-water-cooler-bottle-55mm-screw-handle
- [SIN VERIFICAR]: alto de la cubierta de la estufa (≈ 92 cm), diámetro y largo del garrafón (≈ 27 × 49 cm), alacena a 60 cm sobre la cubierta.
- Refri, silla, pluma y forma de trabajar: `prueba_astra_objetos/` (aprobado por el usuario). Reglas: `docs/COMO_DIBUJAMOS.md`.
- Todo lo demás (pliegues, desgaste, historia de la cocina) es [DECISIÓN DE DISEÑO].

## Comprobaciones

Hechas por `generar.py` (detalle en `comprobaciones.json`):

| Comprobación | Resultado |
|---|---|
| Cada mueble (4 de la sala, 5 de la cocina): tres vistas de 1800 px | APROBADA |
| Primera vista de cada mueble con el ojo a 1.45 m | APROBADA |
| `sala_1`, `sala_2`, `cocina_1`, `cocina_2`: 1920 × 1080, sólo línea, ojo de pie a 1.45 m | APROBADA |
| La cocina usa los mismos modelos que las vistas (huella de la geometría) | APROBADA |
| Refrigerador idéntico al de Astra: se importó su archivo en otro proceso (sólo lectura, sin `__pycache__`) y la huella coincide | APROBADA |
| Silla idéntica a la de Astra (igual) | APROBADA |
| No se escribió nada en `prueba_astra_objetos/`, `prueba_claude_sala/` ni `prueba_claude_objetos/` (fechas de los archivos) | APROBADA |
| Repetición: todo se dibuja otra vez y se compara byte por byte (`repeticion_20261212_022005/`, 34 de 34 imágenes idénticas en 46 s) | APROBADA |
| Mismo ángulo en las tres estufas de `antes_despues_estufa.png`: comparé a mano las fórmulas de las dos cámaras (la de Astra con giro 25° y altura 14° mira igual que la del catálogo) y en la lámina las tres muestran el frente y el costado derecho igual. Fue una revisión de fórmulas, no una prueba con números | APROBADA |
| Que la línea no brinque al mover la cámara | NO EJECUTADA |

Indicador que no decide: pedacitos de tinta sueltos. Sala 1: 43 → 46; sala 2: 14 → 19 (lo nuevo son la foto, la taza, el control y los pliegues); cocina 1: 39, cocina 2: 27; recámara de Astra: 26. Revisé a ojo los recortes: no hay líneas cortadas en guiones.

No abrí `prueba_astra_recamara/`, `prueba_astra_bano/`, `encargo_codex_33.md` ni `encargo_codex_37.md`. Las imágenes las revisé yo, a tamaño completo y en recortes (`revision/`).

Si convence o no, lo decide el usuario.
