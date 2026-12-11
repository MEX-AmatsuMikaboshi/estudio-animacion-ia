# El director

Lo pidió el usuario el 2026-11-28 a las ~20:45: un agente que reciba un pedido, lo traduzca a piezas y se lo pase a la mano. Quien escribe el pedido puede ser una persona, Claude o un modelo local.

## Cómo funciona

1. Alguien escribe un **guion** (un JSON corto) con las piezas, su tamaño, cuál va junto a cuál y la cámara. El instructivo es [`GUION.md`](GUION.md), y es lo mismo que lee el modelo local.
2. El director (`herramientas/trazo_director.py`) hace esto:
   - revisa el guion y, si tiene un error, dice qué corregir;
   - acomoda las piezas ("sobre", "en la punta de", "a la derecha de"...);
   - mira la escena con la cámara;
   - calcula qué parte de una pieza tapa a otra y no repite una línea que dos piezas comparten;
   - ordena los trazos como un diseñador.
3. La mano dibuja:
   - en 3D, la mano v15 c3, aprendida de diseñadores de OpenSketch;
   - en 2D, la mano v12, aprendida de Quick, Draw!, con el orden de trazos de una persona real.

El director no inventa formas ni dibuja: solo decide **qué** va y **dónde**. El **cómo** lo pone la mano.

## Comandos

Se corren desde la raíz del estudio. Todo va en el procesador, salvo "pedir", que usa el modelo local en la gráfica.

```
python -I herramientas/trazo_director.py dibujar guion.json --salida dibujo.png --gif proceso.gif
python -I herramientas/trazo_director.py vuelta  guion.json --salida carpeta/
python -I herramientas/trazo_director.py pedir   "una caja con una pirámide arriba" --salida pedido.png
```

`pedir` le da el instructivo a `qwen3:14b-24k` (Ollama), que escribe el guion. El director lo revisa y, si está mal, se lo devuelve con los errores, hasta 3 veces.

## Pruebas del 2026-11-28

### `prueba1/`: rectángulo, triángulo encima y círculo en la punta

- **2D:**
  - imagen en `casita_2d.png`, proceso en `casita_2d_proceso.gif`;
  - 3 trazos, todos de la mano;
  - forma: 0,11 % del tamaño de media y 0,26 % en el p95;
  - la base del triángulo no se volvió a trazar porque es el borde de arriba del rectángulo.
- **3D:** caja, pirámide y pelota.
  - imagen en `casita_3d.png`, proceso en `casita_3d_proceso.gif`;
  - 82 trazos: 73 de la mano y 9 "de un toque";
  - forma: 0,43 % de media y 1,2 % en el p95;
  - primero va la construcción de todas las piezas y luego el contorno.
- **El modelo local con las palabras del usuario:**
  - en 2D (`pedido_2d*`) y en 3D (`pedido_3d*`), el guion salió válido al primer intento;
  - en 3D copió el ejemplo del instructivo, porque el pedido es el mismo.
- **Pedido nuevo,** que no está en los ejemplos (`pedido_nuevo*`): "tres cajas apiladas, cada una más chica, con un cono en la punta, y a la derecha un cilindro bajito con una pelota encima; míralo de lado y un poco desde abajo".
  - El guion salió válido al primer intento y bien entendido.
  - Ahí apareció un fallo del director: "a la derecha" se tomaba como la derecha del mundo, así que, vista de lado, quedaba enfrente. Además flotaba a la altura de la caja de donde se medía.
  - Corregido: ahora es la derecha en el dibujo y la pieza queda en el piso, junto a toda la pila (`pedido_nuevo_corregido.png`).

### `prueba2/`: la vuelta entera y la subida, cuadro por cuadro

Archivos: guion en `casita_vuelta.json`, video en `vuelta/vuelta.mp4` (22 s, 720×720), 8 vistas en `vuelta/tira.png` y medidas de cada cuadro en `vuelta/vuelta.json`.

- **Qué se ve en el video:**
  1. la mano dibuja la primera vista (5 s, con el tiempo comprimido);
  2. una vuelta entera a la altura de 12°;
  3. la cámara sube a 55° mientras sigue girando;
  4. otra vuelta entera desde arriba;
  5. sube hasta 89°, casi encima;
  6. se queda quieta.
- **188 dibujos nuevos**, uno cada 5°, a 12 dibujos por segundo ("en dos", como el anime). Cada uno sale de la construcción vista con la cámara de ese cuadro; ninguno se calca del anterior.
- **Forma:** de media, 0,46 % del tamaño (peor cuadro 0,71 %); el p95 del peor cuadro es 3,6 %.
- **Trazos:** 17 326 en total; 1 557 (9 %) fueron "de un toque" porque la mano se salió de la guía.
- **Tiempo:** 4,5 min en el procesador.
- **De un cuadro a otro la línea "hierve"** porque cada cuadro se redibuja. Las semillas fijas por pieza y por línea lo bajan, pero no lo quitan. Ver `seguidos.png`, con 4 cuadros seguidos.

#### Otras dos versiones de la misma vuelta (lo pidió el usuario a las ~21:40)

Comando: `--estilos mano_contorno,perfecta`. Están en `prueba2/vuelta/`.

- **Solo el contorno a mano** (`vuelta_solo_contorno.mp4`, `tira_mano_contorno.png`): los mismos dibujos de la mano, pero sin pintar la construcción azul.
- **Líneas perfectas** (`vuelta_perfecta.mp4`, `tira_perfecta.png`): el contorno exacto que calcula el cerebro de la forma, sin la mano. Tiene grosor parejo, no tiembla y no se pasa de la esquina: es "el dibujo de computadora". En la entrada, las líneas aparecen a velocidad pareja, en el orden del guion.
- **Las dos lado a lado** (`comparacion.mp4`): a la izquierda la mano, a la derecha la computadora, con la misma cámara en cada cuadro.

Sin la construcción debajo, el contorno de la mano se ve más suelto: los tramos cortos, lo que se pasa de la esquina y los repasos quedan a la vista. Con la construcción, eso se lee como boceto de diseñador.

### Qué tapa a qué (`revisar_tapado.py`)

Lo calculado se comparó con un método aparte: caminar el rayo en 4 000 pasitos y preguntar en cada uno si está dentro de otra pieza.

- **Casita:** 0 desacuerdos en 13 296 puntos de 72 vistas.
- **Torre** (caja, cilindro, cono y pelota): 1–3 en 13 356, todos roces de la orilla del cono.

## Lo que falta o está flojo

- La relación "giro" de una pieza no cambia dónde se apoyan las demás (se usa la caja sin girar).
- Las piezas no chocan entre sí: si el guion encima dos cosas, el director no lo evita.
- En 3D, la mano se sale de la guía en ~10 % de los trazos y esos van "de un toque", sin la mano. Es lo mismo que en T15–T16.
- El juez (humano o máquina) no se ha pasado por estas escenas.
