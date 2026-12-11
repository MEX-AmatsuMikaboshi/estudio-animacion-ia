# La estación y el tren de paso

La cámara mira a lo largo del andén desde debajo de la cubierta. A la izquierda queda la expendedora y, un poco más atrás, la banca. A la derecha, los puntos y el resalte de la franja marcan el borde junto a las vías. El vagón se aproxima, pasa detrás de las columnas y sale por la derecha. El periódico plegado de T63 se levanta con la ráfaga, da vueltas y vuelve al piso.

[Andén](anden.png) · [Video](estacion.mp4) · [Tira](tira.png) · [Medidas](medidas.json) · [Fuentes](FUENTES.md).

## Cómo se dibujó

- [DECISIÓN DE DISEÑO] Una sola cámara fija deja que el paso se lea contra vigas, columnas y vías inmóviles. El vagón conserva el casco, las puertas y las ventanas. Cerca de la cámara se omiten los vidrios de las puertas y se añaden líneas afinadas en la dirección de las vías.
- [DECISIÓN DE DISEÑO] Cada pose del vagón ocupa cuatro cuadros del video. El periódico puede cambiar de pose cada dos cuadros. El periódico conserva la malla, el doblez y la portada de su ejercicio anterior. Su vuelo sigue poses dibujadas. [Periódico de T63](../../nivel_12_peso_en_movimiento/periodico/RESULTADO.md).
- El fondo y el paso están entintados en gris con la línea digital vigente del estudio. El plano y el letrero son ficticios. [Fichas del andén](../../catalogo_objetos/INDICE.md#decimotercera-tanda--estación).

## Comprobaciones

| Prueba | Resultado |
|---|---|
| Fondo y franja del andén | APROBADA. [MEDIDO] 1 920 × 1 080 en gris. Hubo 614 134 comprobaciones de visibilidad sin desacuerdos. Se ven el letrero, la banca, la expendedora, la franja táctil y los rieles de la segunda vía. |
| Contacto del tren y del papel | APROBADA. [MEDIDO] En 1 331 instantes, el papel se mantuvo dentro del andén, sin cruzar el piso, los muebles ni las columnas. El vagón guardó 360 mm de separación del borde del andén. |
| Recorrido del papel | APROBADA. [MEDIDO] Avanzó 1 590 mm a lo largo del andén. En el punto más alto quedaron 573 mm bajo su borde inferior. Empieza y termina apoyado. |
| Video y visibilidad | APROBADA. [MEDIDO] 5,58 s a 1 920 × 1 080, con 134 cuadros a 24 fps, 67 pares idénticos y gris neutro en toda la secuencia. El vagón aparece en 18 poses y el render ejecutó 25 018 057 comprobaciones de visibilidad sin desacuerdos. |
| Variantes del catálogo | APROBADA. [MEDIDO] Tres objetos, 72 vistas en total. El verificador decodificó los tres videos y comprobó que cambiar el ancho modifica el dibujo y que cada vuelta vuelve a la misma imagen. [Verificación común](../../catalogo_objetos/verificacion.json). |

Al revisar la tira, el frente aparece primero entre las columnas. Las líneas de velocidad se distinguen cuando el costado ocupa la derecha del plano. El periódico se alza durante el paso, se queda un momento en el aire después de la salida del tren y se desliza un poco antes de detenerse.

Desde la raíz del estudio, un comando regenera la imagen, el video, la tira y las medidas.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_10_escenas/estacion/generar.py
```

La verificación común del catálogo se ejecuta desde la misma carpeta.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/catalogo_objetos/verificar_catalogo.py --solo expendedora_bebidas banca_anden letrero_anden
```
