# Resultado del encargo 35: la sala, segunda vuelta

Claude Opus 5.5 por CLI, 2026-12-11, de 19:22 a 20:01 (unos 40 min de los 120 permitidos). Sólo procesador.

**Qué abrir primero:** `sala_1.png` y `sala_2.png` (el mismo cuarto desde dos lados), luego `comparacion_sofa.png`. Para ver la tela de cerca: `sofa/02_tres_cuartos.png`.

## Qué hay

- **Sofá y mesa de centro** rehechos; **mueble de tele con tele** y **planta grande** (costilla de Adán) nuevos. Cada uno en su carpeta con `01_ojos`, `02_tres_cuartos` y `03_arriba` de 1800 px, y sus pasadas en `versiones/` (sofá 11, mesa 4, mueble 4, planta 7).
- **Lo que cuenta quién vive ahí**, cada cosa con su causa (`CRITERIO.md`): el asiento izquierdo hundido y su respaldo caído, el cojín aplastado contra el brazo, la cobija sobre el otro brazo, el cuaderno abierto con el lápiz, la planta volteada hacia la ventana y amarrada a su tutor, el calendario con un día marcado, el reconocimiento escolar enmarcado y un poco chueco.
- **Comando:** `python -I proyectos/02_trazo_natural/prueba_claude_sala/generar.py` (con `--repetir` lo hace todo en una carpeta nueva y compara). Los modelos van aparte de la escena: `sofa.py`, `mesa.py`, `mueble_tv.py`, `planta.py`; `cuarto.py` sólo los acomoda y pone las dos cámaras. `tinta.py` es la pluma de Astra con dos cambios marcados.

## Qué aprendí de Astra

1. **La línea sale de qué pieza está adelante.** Por eso no se corta. Lo apliqué a las telas: cada cojín es cara + banda, y la costura es el borde entre las dos; el cojín suelto son dos caras y su costura. Ya no hay trazos que se puedan esconder a medias.
2. **Escribir antes de dibujar** qué se ve, dónde pesa y qué no se pone.
3. **Cada huella con su causa**, y pocas.
4. **Revisar grande y en recortes**, y corregir lo que se ve falso, no lo que se mide bien.
5. Algo que agregué al encontrar guiones: las líneas de adentro (pliegues, cuadrícula del calendario) van separadas 3–5 mm de la tela **por su normal**. Si no, en las curvas se esconden a ratos detrás de su propia superficie.

## Qué sigue sin convencerme

- La cobija de la cama de Astra sigue siendo mejor tela que cualquiera de las mías: la mía cae bien sobre el brazo, pero tiene menos pliegues trabajados.
- En `sala_2` la planta se ve de lado y sus hojas parecen plumas. Es lo que pasa si mira a la ventana; girarla hacia la cámara rompería su causa.
- Los cables de la tele casi no se ven en ninguna toma: quedan detrás del mueble, como en una casa de verdad.
- La arruga del tapete entre la mesa y la tele es muy suave; puede no notarse.

## Fuentes (sólo se miraron)

- Sala de *Visual Novel House Backgrounds*, Spiral Atlas, CC BY 3.0: https://opengameart.org/content/visual-novel-house-backgrounds (planta junto a la ventana, piso de duela, cojines con puntas).
- *Recuerdos del ayer*, galería oficial de Studio Ghibli, G0454: https://www.ghibli.jp/gallery/omoide004.jpg (tele en mueble bajo, planta al lado, calendario en la pared). Nada se calcó.
- La pluma y el método: `prueba_astra_objetos` (encargo 32) y `docs/COMO_DIBUJAMOS.md`. Medidas, pliegues y huellas: [DECISIÓN DE DISEÑO].

## Comprobaciones

| Qué | Resultado | Cómo |
|---|---|---|
| Tres vistas de 1600 px o más por mueble | APROBADA | `comprobaciones.json`: 1800 × 1800 las 12 |
| `sala_1` y `sala_2` de 1920 × 1080, sólo línea | APROBADA | modo L (sin color), tinta en 3.9 % de los píxeles; la pluma no rellena superficies |
| El cuarto usa los mismos modelos que las vistas | APROBADA | huella de cada modelo igual en vistas y cuarto |
| Ojo de pie a 1.45 m en las dos tomas y en la primera vista de cada mueble | APROBADA | `registro.json` |
| Repetición exacta | APROBADA | 15 de 15 imágenes idénticas en `repeticion_20261211_195929` (24 s). `repeticion_20261211_195658` es de una versión anterior del cuarto, no de la final |
| Cero líneas cortadas en guiones | APROBADA a ojo | recortes de cojines, cobija, cortina y calendario. El indicador automático (`pedacitos.py`) marca en `sala_1` sobre todo las palabras del cuaderno, que van sueltas a propósito |
| Patas firmes sobre el tapete | APROBADA a ojo | `revision/v3_sala1_mesa.png` |
| Sólo procesador, a lo más 2 de 4 núcleos, sin Ollama | APROBADA | cada proceso fijado a un núcleo (`nucleo.py`); nunca más de dos a la vez |
| Sólo se escribió en esta carpeta | NO EJECUTADA | por construcción; no pude correr `git status` desde aquí |
| Que la línea no brinque al mover la cámara | NO EJECUTADA | fuera del encargo |

Si convence o no, lo decide el usuario.
