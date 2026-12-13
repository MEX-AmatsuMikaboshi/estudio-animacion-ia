# Encargo 38: la cocina corregida y el cuarto del hijo

Lo hizo Claude Opus 5.5 por CLI, solo con el procesador. Si convence o no, lo decide el usuario.

**Abrir primero:**
1. `cocina/antes_despues.png`. Mirar el mantel, la alacena y el azulejo.
2. `cuarto/cuarto_1.png` y `cuarto/cuarto_2.png`. Mirar la cobija.
3. `cuarto/mochila/antes_despues.png`.

## Qué se hizo

**Antes de dibujar**, comparé la recámara de Astra con mi cocina y lo anoté en `CRITERIO.md`. Ella usa carpintería real, curvas, una veta distinta por tabla y tela calculada desde el paño extendido. De su código copié a esta carpeta la presión de la pluma por material y el perfil suave. Agregué algo nuevo: en la tela sale línea también cuando un doblez tapa otra parte de la misma tela.

**Parte 1, la cocina (los seis puntos de la revisión del director):**
1. **Mantel.** Ahora es de tela: da la vuelta en el canto, cae con pliegues y en las esquinas cuelga en punta. Ya no hay rayas en el aire.
2. **Curvas.** La tapa de la olla y el garrafón se rehicieron con perfiles de 30 a 40 puntos. Ninguna pieza torneada tiene menos de 96 lados.
3. **Azulejo.** Son piezas enteras con remate en los cuatro lados. Además, las orillas de la tapa de vidrio caen a media pieza, para que no se vean rayas paralelas.
4. **Puertas.** Son de marco y tablero, con veta. La alacena quedó abierta y se ven los frascos, las tazas y el plato. La puerta vencida de la tarja se nota.
5. **Tortillero, salero y esponja.** El tortillero ahora es un chiquihuite con servilleta. El salero tiene su pimentero. La esponja tiene dos capas y al lado está la botella de jabón.
6. **Loseta.** Tiene una sola grieta limpia, de junta a junta, y la esquina despostillada está cerrada.

Para que la pared no quedara vacía agregué un reloj, un colgador con espumadera, cucharón y pala, un calendario sin letras y un apagador.

**Parte 2, el cuarto del hijo.** Todo son modelos separados. Cada pieza nueva tiene tres vistas de 1800 px en `cuarto/<pieza>/`:
- **Cama** (`cama.py`). Es de pino, con postes, barrotes y piecera, y rayones de zapato abajo. La sábana tiene una esquina zafada y el hueco del cuerpo. La cobija quedó empujada en S hacia los pies, cae por el lado de la salida hasta el piso y se junta ahí. La almohada está aplastada y subida a los barrotes. Tuvo cinco pasadas.
- **Escritorio y silla** (`escritorio.py`). Encima está la tarea a medias, en el mismo cuaderno de la sala (`mesa.py` copiado tal cual), con el libro de texto, el lápiz, la goma, el sacapuntas y las virutas, el estuche y la lámpara de brazo. La silla quedó jalada y girada hacia la puerta.
- **Mochila** (`mochila.py`). Tiene volumen que pesa abajo, bolsa de enfrente, bolsa del costado, tirantes, asa, etiqueta sin letras y un cuaderno asomándose. En la lámina de antes y después el ángulo del catálogo (giro 221°, 17° arriba) se igualó a ojo, porque el catálogo y este código no miden el giro igual: tres cuartos de frente, 17° arriba.
- **Balón, camioneta y trompo** (`juguetes.py`). El balón tiene las costuras del icosaedro truncado, calculadas.
- **Librero chico** (`repisa.py`), con libros y un bote de colores. El trompo, de 10 cm y con su cordón suelto, quedó tirado en el piso entre la cama y el escritorio.
- **Cuarto** (`cuarto_hijo.py`). Tiene duela, ventana con cortinas, el horario y el dibujo del niño, el banderín y el trofeo de su equipo, un perchero con gorra y cuerda de saltar, y la puerta. No hay personajes.

Todo lo que se vio falso en cada pasada, y cómo se corrigió, está en `REVISION.md`.

## Qué sigue sin convencer

- **La cobija.** De arriba todavía tiene pocos pliegues, comparada con la de Astra. La esquina zafada de la sábana es discreta.
- **El trompo.** En el piso, a unos 45 px, se lee como trompo en las dos cámaras, pero es chico. Visto de punta parecía yoyo o ratón de computadora, por eso está girado de lado.
- **El tiempo de trabajo.** La sesión se cortó de 02:36 a 14:38. Conté las 3 horas desde que reanudé.
- **El indicador de pedacitos sueltos.** En la cocina subió de 39 a 80. Los revisé: son marcas buscadas (agujeros, tejido, marcas del reloj y del horario), no guiones.
- **La puerta abierta de la alacena.** Solo se nota en la cámara 1. Desde la cámara 2 se ve casi de frente, como se vería en la realidad.

## Fuentes

- Spiral Atlas, *Visual Novel House Backgrounds*, "single bedroom", con licencia CC BY 3.0: https://opengameart.org/content/visual-novel-house-backgrounds. Solo se miró, para el armado del cuarto.
- La recámara de Astra (`prueba_astra_recamara/`). De ahí vienen la pluma por material, el perfil suave y el método de la tela, con cita en cada archivo.
- La mochila toma la escala del catálogo: Bokhari B1201, 350 × 120 × 400 mm, https://bokhari.no/wp-content/uploads/B1201-Backpack.pdf#page=1.
- Marcadas [SIN VERIFICAR] porque son de uso común: el colchón de 90 × 190 cm, el escritorio de 72 cm y el balón número 4. El balón es [CÁLCULO]. Las historias y el acomodo son [DECISIÓN DE DISEÑO].

## Comprobaciones (`comprobaciones.json`)

- **Tres vistas de 1600 px o más** en las 13 piezas: APROBADA.
- **Ojo a 1.45 m** en los muebles y en las cuatro tomas: APROBADA.
- **Las cuatro tomas** miden 1920 × 1080, en escala de grises, y la tinta oscura cubre del 4.6 al 6.1 %: APROBADA. Esto mide la cantidad de tinta, no si hay rellenos. Que sean solo línea lo revisé a ojo.
- **Las escenas usan los mismos modelos que las vistas**, comparando la huella de cada modelo: APROBADA.
- **El cuaderno es el mismo modelo que el de la sala**: APROBADA.
- **No se escribió nada fuera de esta carpeta**: APROBADA. En la primera corrida salió FALLIDA, porque dos `REVISION_DIRECTOR.md` tienen hora 02:24:24. Los escribió el director junto con el encargo, antes de que yo empezara, y ajusté la hora de inicio.
- **Repetición** (`generar.py --repetir`): APROBADA. Salieron 45 de 45 imágenes idénticas en 128 s; la última está en `repeticion_20261212_153452/`. Las de las 15:21 y 15:29 se hicieron antes de los últimos cambios al trompo y se dejan como registro; también salieron 45 de 45.
- **Solo procesador**: APROBADA. El código desactiva CUDA y fija el proceso a un núcleo, y no se usó Ollama.
- **Revisión a ojo con acercamientos** (líneas cortadas o en el aire, curvas en pedazos, cosas que no se entienden, superficies vacías): hecha. Lo encontrado está en `REVISION.md`.
- **Commits y subidas a GitHub**: NO EJECUTADAS, como pide el encargo.

## Cómo repetirlo

```
python -I proyectos/02_trazo_natural/prueba_claude_cuarto/generar.py
python -I proyectos/02_trazo_natural/prueba_claude_cuarto/generar.py --repetir
```

Para ver una pieza o una toma sola: `mirar.py`. Para hacer acercamientos: `acercar.py`.
