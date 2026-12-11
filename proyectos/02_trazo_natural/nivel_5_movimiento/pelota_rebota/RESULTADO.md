# T27 · La pelota que rebota

La pelota cae, da tres rebotes cada vez más bajos y aterriza en el último dibujo. A conserva la forma redonda. En B se ensancha al golpear y se estira en el dibujo anterior y en el siguiente cuando lo hay. Las dos versiones llevan los mismos tiempos y se hicieron con el director v5 y la mano v15 c3 en CPU, siguiendo la indicación más reciente del director. [Criterio previo](criterio.md) · [Fuentes y explicación](../../../../investigacion/14_trazo_natural/movimiento/como_se_anima.md)

| Cámara | A · Sin deformación | B · Aplasta y estira | Comparación por dibujos |
|---|---|---|---|
| Fija | [Video A](fija_A.mp4) | [Video B](fija_B.mp4) | [Tira fija](tira_fija.png) |
| En órbita | [Video A](orbita_A.mp4) | [Video B](orbita_B.mp4) | [Tira en órbita](tira_orbita.png) |

En la [hoja de espaciado](hoja_espaciado.png) están superpuestos los 36 dibujos de cada versión. Los puntos indican dónde cae el centro de la pelota en cada dibujo. Al acercarse a la cima, se reduce la separación vertical entre ellos. La primera caída y los tres saltos se distinguen por color.

## Examen del movimiento

Los resultados de la tabla son **[MEDIDO]**. El diámetro original es la unidad de referencia. La mano hizo los 2 858 trazos de contorno de las cuatro tomas.

| Prueba | Resultado | Estado |
|---|---|---|
| Trayectoria y forma | Error máximo del centro de 2,22 × 10⁻¹⁶ diámetros frente a la referencia independiente. El peor error medio de la tinta respecto de la guía fue 0,306 % del tamaño proyectado de la pelota. | APROBADA |
| Deformación | Error relativo de volumen ≤ 2,22 × 10⁻¹⁶. El área proyectada de B cambió como máximo 3,64 % con cámara fija y 3,70 % en órbita, ambas en el cuadro 12, frente al tope de 5 %. | APROBADA |
| Contacto | Los dibujos 14, 38, 56 y 70 tocaron el piso y se mantuvieron dos cuadros cada uno. La menor separación en los demás dibujos fue 0,0833 diámetros. | APROBADA |
| Cadencia | Cada MP4 tiene 72 cuadros a 24 fps, con duración de 3 s. Al decodificar cada video se obtuvieron 36 parejas consecutivas con imágenes idénticas dentro de cada pareja. | APROBADA |
| Visibilidad | 295 200 muestras sin desacuerdos entre el recorte y la prueba independiente por rayos, con 13 cruces del borde en cada toma orbital. La presencia de tinta verde coincidió con la presencia esperada de la marca en los 144 dibujos. | APROBADA |

En cámara fija, la marca conserva algún fragmento visible durante toda la toma. En órbita se recorta al llegar al borde izquierdo, queda detrás de la pelota del cuadro 26 al 47 y reaparece por el derecho en el 48 en ambas versiones. En las tiras vi que la pelota se posa sobre la sombra y se separa otra vez. En los impactos, la tinta del contorno se extendió 1,68 a 2,99 px por debajo del punto de contacto proyectado. La proyección de la parte baja de la pelota, vista desde arriba, y el ancho del trazo se superponen con la sombra. En las tiras se distinguen pequeñas ondulaciones en el borde de arriba.

## Naturalidad de los trazos

| Toma | Trazos de la mano en la prueba | Exactitud equilibrada del juez | Naturalidad del trazo |
|---|---:|---:|---:|
| Fija A | 720 | 81,8 % | 74,8/100 |
| Fija B | 709 | 83,0 % | 75,6/100 |
| Órbita A | 720 | 82,0 % | 76,0/100 |
| Órbita B | 709 | 83,3 % | 76,5/100 |

[MEDIDO] El juez se entrenó cuatro épocas con 7 974 contornos humanos y 4 356 trazos de la mano dibujados con otras semillas y cámaras. En la prueba, acertó en 90,5 % de los 12 323 contornos humanos reservados y en 73,2–76,0 % de los trazos de la mano, según la toma. El índice de naturalidad del grupo humano reservado fue 86,3/100. Los finales del trazo fijo fueron más lentos que los del grupo humano. La referencia incluye contornos de otros objetos y curvas de diversos tipos. El reparto de personas y los resultados por rasgo están en el [examen numérico](examen.json). El juez se reporta como diagnóstico por indicación del director. **Revisión externa NO EJECUTADA** en esta prueba de movimiento.

## Cómo repetirlo

[DECISIÓN DE DISEÑO] Los dos trazos de la marca se dibujaron con la mano sobre una plantilla y se fijaron a la superficie. La semilla compartida mantiene el carácter del contorno durante el salto. Los trazos claros del piso y la sombra permiten leer la separación entre la pelota y el piso. El giro de la pelota sigue el avance hacia la derecha. [Criterio y ecuaciones](criterio.md)

Desde esta carpeta, cada comando regenera sus salidas.

```powershell
python -I -B animar.py fija
python -I -B animar.py orbita
python -I -B diagnostico.py --entrenar
```

El último comando entrena el juez y recalcula el examen. Para medir con el juez guardado se usa `python -I -B diagnostico.py`. Las mediciones por dibujo y los datos de los cuadros decodificados están en [cámara fija](mediciones_fija.json) y [órbita](mediciones_orbita.json). El [registro de entrenamiento](juez_entrenamiento.json) guarda los tamaños de los grupos, las semillas y la pérdida por época.
