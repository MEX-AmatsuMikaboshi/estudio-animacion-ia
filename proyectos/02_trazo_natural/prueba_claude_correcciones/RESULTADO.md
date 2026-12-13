# Encargo 45: los objetos que fallaban en el catálogo

Claude Opus 5.5 por CLI, 2026-12-12, solo con el procesador. **Si convence o no, lo decide el usuario.** El catálogo no se tocó: las 12 entradas para cambiarlo están listas en [`entradas_catalogo.json`](entradas_catalogo.json) (sección `objetos`; lo de `solo_para_medir` no va al catálogo).

**Abrir primero: [`lamina_antes_despues.png`](lamina_antes_despues.png)**: arriba el original y abajo el arreglo, en los mismos tres ángulos. Luego la [hoja de la mochila](mochila/hoja_vistas.png) y la [de la playera](plancha_burro/hoja_vistas.png).

## Qué se arregló (12 objetos)

| Objeto | La falla | Qué se hizo |
|---|---|---|
| Mochila | Los pliegues hacían una carita; de lado, el asa flotaba; el cuaderno parecía tabla; los tirantes ganaban y perdían líneas | Dos pliegues nacen de la esquina del cuaderno y bajan hacia el lado vacío, con su cresta en el modelo; nada hace par. El asa entra en la tapa, con su costura. El cuaderno tiene dos pastas y el bloque de hojas, y la pasta de enfrente se abre arriba. La tela ya no saca líneas por salto de profundidad, y los tirantes se tuercen al bajar y no son clones (regla 11) |
| Cama individual | La cobija llegaba al piso doblada en ángulo recto | Da una vuelta ancha, de 7.5 cm de radio, y lo que sobra se junta en ondas que se van apagando hasta que la orilla queda en el piso. Cada tramo mide lo mismo que estirado (regla 14) y los dobleces se calculan para cada cámara (regla 20). La cobija es 12 cm más ancha para que haya tela que juntar. De paso se quitó una línea punteada que ya traía la cobija en su segundo doblez (regla 9) |
| Trompo | Casi no se reconocía | Está acostado, como queda quieto: se apoya en la púa y en el hombro. Tiene botón, casquillo, ranuras, tres quiñas, tres vueltas de cordón y la ficha en la punta del cordón |
| Balón | Se veía simple | Gajos inflados con la costura hundida, aplanado abajo por su peso, con válvula y dos raspones |
| Camioneta | Se veía simple y el frente miraba de lado | Ya mira a la cámara de 0°. Tiene salpicaderas, estribos, ejes, defensa de atrás, la orilla de la caja enrollada, parrilla, puertas con manija, pestañas y una abolladura |
| Cómoda | Por atrás, el espejo era un aro vacío | Tapa de triplay clavada al marco, con diez clavitos y su veta |
| Lavabo | El espejo flotaba y por atrás se veían los reflejos | Va con su tramo de muro, con zoclo y remate del azulejo. Las marcas planas reciben su normal: los reflejos solo se ven del lado del vidrio |
| Regadera | Por fuera se veía el azulejo | Los dos muros tienen 10 cm de grueso y por fuera son lisos |
| Tendedero | Por atrás, la sábana era una hoja lisa | La hoja de atrás tiene su dobladillo, sus orillas y sus pliegues, recorridos para que no sean clones |
| Taza con plato | Pedacitos sueltos a 270° y 38° | Eran las dos puntas del asa, que asomaban por dentro de la taza (lo encontraron `buscar_sueltos.py` y `quien_dibuja.py`). Ahora terminan dentro de la pared. La cucharita no tenía la culpa y no cambió |
| Manguera | El chapetón no tenía muro y la bajada al piso hacía pico | Tramo de muro de patio con remate y dos marcas con causa (regla 23): la orilla de la humedad bajo la llave, que gotea, y una grieta chica. La bajada dobla en curva: se quitaron los dos cortes que hacían el pico |
| Playera del burro | El cuello era un óvalo en medio y las mangas parecían de papel | El escote nace en la orilla de arriba: la U de enfrente y el de atrás, cada uno con su resorte. Las mangas son tubos aplastados, con dos arrugas desde la axila y la boca abierta |

Cada objeto tiene su carpeta con `hoja_vistas.png` (16 vistas), `vuelta.mp4` (72 cuadros), `antes_despues.png`, `peor.png` (los tres cuadros del peor parpadeo) y `datos.json`.

## Qué no se arregló

- **Regla 24 en ropero, librero y alacena: no quedó mejor, así que se queda el original.** La regla sí se aplicó (`contar_normales.py`: las marcas con normal pasan de 53 a 68 % en el ropero, de 29 a 35 % en el librero y de 40 a 56 % en la alacena). Pero el peor parpadeo casi no cambia, porque no lo causan las marcas de adentro. Lo causa el contorno: una cara grande o una puerta queda de canto y se vuelve raya en un solo cuadro. Para eso hace falta otra solución, por ejemplo vueltas con pasos más chicos al animar. Por eso están en `solo_para_medir`.
- **Mochila: el peor parpadeo no bajó** (7.11 → 8.78 %, a 255°). Pasa cuando la mochila queda de lado y los tirantes se alinean con el cuerpo: es el contorno, no una línea que se prenda y se apague. Las líneas de los tirantes que iban y venían sí se quitaron.
- **Cama**: en el piso hay poca tela, así que el montón es bajo: una ola cerca de la cama que se aplana hacia la orilla. En la primera pasada las ondas eran parejas, la orilla libre quedaba en el aire y desde los pies parecía una lona parada; eso se corrigió. Para un montón más grande haría falta más tela o que caiga también por los pies.
- **Regadera**: su peor parpadeo subió (6.09 → 9.55 %, a 275°), porque ahora el muro grueso queda de canto en ese giro.

## Avisos para el director

- **Cuarto del hijo**: el trompo nuevo ya viene acostado y la camioneta nueva ya mira a −Z. `prueba_claude_cuarto/cuarto_hijo.py` los gira por su cuenta (línea 339 la camioneta y línea 347 el trompo, `ry(20)@rz(76)`). Si el cuarto se vuelve a dibujar con estos módulos, hay que quitar o ajustar esos giros. Este encargo no tocó el cuarto.
- **Fichas**: lavabo y manguera ahora traen su tramo de muro, y la ficha debe decirlo (regla 21). Las fichas las escribe `catalogo_casa/fichas.py` desde `fichas_texto.md`, que este encargo no tocó.
- **Camioneta**: a 38°, dentro de la caja se ve la joroba de las salpicaderas de atrás, como los pasos de rueda de una camioneta de verdad.

## El parpadeo, antes y después

Mismo método de `PRUEBA_VUELTA.md`: 72 cuadros, 5° entre cuadro y cuadro, 20° de altura y 720 px. El "antes" se volvió a medir aquí y sale **igual** al del catálogo en los 16 casos (columna de comprobación).

| Objeto | Parpadeo medio | Peor antes (cuadro, giro) | Peor después (cuadro, giro) | Salto de pedazos | Comprobación con el catálogo | Margen hoja / vuelta |
|---|---|---|---|---|---|---|
| Mochila | 1.01 → 1.14 % | 7.11 % (51, 255°) | 8.78 % (51, 255°) | 55 → 61 | 7.11 % (igual) | 25 / 28 px |
| Cama individual | 1.04 → 1.07 % | 8.63 % (52, 260°) | 9.56 % (52, 260°) | 88 → 77 | 8.63 % (igual) | 25 / 28 px |
| Balón | 0.65 → 0.31 % | 2.42 % (45, 225°) | 1.14 % (60, 300°) | 87 → 98 | 2.42 % (igual) | 24 / 28 px |
| Camioneta (gira 90° respecto al original) | 0.66 → 0.79 % | 6.39 % (18, 90°) | 4.78 % (0, 0°) | 94 → 70 | 6.39 % (igual) | 25 / 28 px |
| Trompo | 0.20 → 0.53 % | 1.08 % (49, 245°) | 3.33 % (59, 295°) | 16 → 32 | 1.08 % (igual) | 25 / 28 px |
| Cómoda | 0.83 → 0.82 % | 6.91 % (18, 90°) | 6.25 % (18, 90°) | 118 → 118 | 6.91 % (igual) | 24 / 27 px |
| Lavabo (con muro) | 0.63 → 0.74 % | 10.58 % (53, 265°) | 5.87 % (21, 105°) | 33 → 19 | 10.58 % (igual) | 25 / 28 px |
| Regadera | 1.56 → 1.62 % | 6.09 % (35, 175°) | 9.55 % (55, 275°) | 155 → 132 | 6.09 % (igual) | 25 / 28 px |
| Tendedero | 1.04 → 0.99 % | 14.26 % (18, 90°) | 13.69 % (18, 90°) | 12 → 12 | 14.26 % (igual) | 25 / 28 px |
| Taza con plato | 0.16 → 0.16 % | 0.79 % (13, 65°) | 0.81 % (13, 65°) | 16 → 16 | 0.79 % (igual) | 24 / 28 px |
| Manguera | 0.15 → 0.54 % | 0.84 % (46, 230°) | 2.88 % (43, 215°) | 5 → 8 | 0.84 % (igual) | 25 / 28 px |
| Plancha en su burro | 0.48 → 0.48 % | 3.79 % (53, 265°) | 3.76 % (53, 265°) | 44 → 40 | 3.79 % (igual) | 24 / 27 px |
| *Regla 24:* ropero | 2.14 → 2.28 % | 10.67 % (19, 95°) | 10.82 % (1, 5°) [10.45 % a 95°] | 89 → 70 | 10.67 % (igual) | 25 / 27 px |
| *Regla 24:* librero | 1.07 → 1.07 % | 11.67 % (18, 90°) | 11.58 % (18, 90°) | 119 → 89 | 11.67 % (igual) | 24 / 28 px |
| *Regla 24:* alacena | 1.65 → 1.63 % | 11.94 % (17, 85°) | 12.06 % (17, 85°) | 62 → 68 | 11.94 % (igual) | 24 / 28 px |
| *Regla 24:* lavabo sin muro | 0.63 → 0.59 % | 10.58 % (53, 265°) | 10.07 % (53, 265°) | 33 → 33 | 10.58 % (igual) | 25 / 28 px |

En palabras sencillas:
- Los arreglos no empeoraron el giro, salvo la regadera y, por poco, la mochila y la cama. En la cama el pico está en el mismo cuadro antes y después: es el costado de la cama que queda de canto, no la cobija. La manguera y el trompo suben, pero siguen entre los que mejor giran (menos de 3.5 %).
- El lavabo mejoró mucho (10.6 → 5.9 %): con el muro, el espejo ya no se queda solo cuando queda de canto.
- La regla 24 sola casi no cambia el parpadeo de los muebles. Solo baja un poco los pedazos sueltos en el librero (119 → 89) y en el ropero (89 → 70). Los picos los causa el contorno.

## Comprobaciones

| Qué | Resultado | Cómo |
|---|---|---|
| Cada arreglo mirado en las 16 vistas | APROBADA | Hojas de todos, con acercamientos de las dudas en `revision/` |
| Lo demás se ve igual | APROBADA | Los objetos de Astra cargan su módulo original sin copiarlo y solo agregan o cambian la función marcada «45». En los de Claude cambia solo lo marcado «45» |
| La medida de "antes" es igual a la del catálogo | APROBADA | 16 de 16, columna de comprobación de la tabla |
| Los 12 objetos con hoja, vuelta y antes y después | APROBADA | Los 12 videos se abren con 72 cuadros de 720 × 720 px |
| Nada recortado | APROBADA | Margen mínimo de 24 px en las hojas y 27 px en las vueltas |
| Se repite igual (`--repetir`) | APROBADA | Mochila, taza, cama y trompo dibujados otra vez en `repeticion/`: 12 de 12 archivos idénticos byte por byte (hoja, antes y después, y video). Los otros 8 no se repitieron |
| Las entradas cargan con `catalogo_casa/generar.py` cambiando solo carpeta y módulo | NO EJECUTADA | No se corrió ese programa porque escribe en la carpeta del catálogo. El `generar.py` de aquí usa su misma pluma (`PlumaAstra`) y sus mismas medidas, y lo importa sin cambiarlo |
| Solo procesador, 2 núcleos y sin Ollama | APROBADA | CUDA apagado, un hilo por proceso y procesos fijados a los dos últimos procesadores lógicos |
| No se escribió fuera de esta carpeta | APROBADA por fecha | Todo se corre con `-I -B` (sin `__pycache__`) y las salidas van aquí. En el catálogo y en las 7 carpetas de origen, lo más nuevo es de antes de las 20:04, y no hay `__pycache__` nuevo. `git status`: BLOQUEADA, sin permiso |
| Visto bueno del usuario | NO EJECUTADA | Lo decide él |

**Tiempo:** cerca de una hora de reloj (de 20:04 a 21:00 según la hora de los archivos), dentro del tope de 3 horas. No hubo que recortar nada.

## Cómo repetir

```powershell
python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/copiar_plumas.py
python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/generar.py --todos --lamina
python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/generar.py --repetir mochila servicio cama_individual trompo
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_claude_correcciones/resumen.py
```

Otros comandos:
- `--rapido NOMBRE` dibuja solo los tres ángulos.
- `--vista NOMBRE GIRO ALTURA [--antes]` deja una vista grande en `revision/`.
- Ayudas de revisión: `ver_tinta.py`, `diferencia.py`, `buscar_sueltos.py`, `quien_dibuja.py`, `revisar_cuchara.py` y `contar_normales.py`.

## De dónde salió cada cosa

- **Pluma de Claude** (`tinta_claude38.py`): copia de `prueba_claude_cuarto/tinta.py` con estos cambios, cada uno explicado en su encabezado:
  - la regla 24;
  - el pincel sin pedacitos de `prueba_astra_cocina/tinta.py`;
  - la `tela_lisa`;
  - los dobleces calculados de la regla 20, tomados de `prueba_comedor_cortinas/cortinas.py`;
  - la línea de la tela que se tapa a sí misma entra poco a poco, como en la pluma de la cocina de Astra;
  - entre dos piezas seguidas de la misma tela no se dibuja junta.
- **Plumas de Astra con regla 24** (`tinta_bano45.py` y `tinta_recamara45.py`): las hace `copiar_plumas.py` desde las originales. El único cambio es el adelgazado de `RECETA_8.md`.
- **Mochila**: copia de `prueba_claude_cuarto/mochila.py`.
- **Cama y juguetes**: usan los originales y cambian solo las funciones copiadas aquí.
- **Objetos de Astra**: cargan su módulo original y le agregan piezas o cambian una función (la taza en el servicio, `camino` en la manguera y `camiseta` en la plancha).
- **Fuentes**:
  - Que los pliegues nacen de un punto de apoyo es la regla de siempre en el dibujo de telas (Burne Hogarth, *Dynamic Wrinkles and Drapery*, Watson-Guptill, 1995) [SIN VERIFICAR la página].
  - La ficha de corcholata en el cordón del trompo y la medida de la cobija son de uso común [SIN VERIFICAR].
  - Lo demás es [DECISIÓN DE DISEÑO].
