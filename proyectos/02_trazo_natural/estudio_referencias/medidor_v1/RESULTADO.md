# T88 · Encajar nuestros objetos sobre dibujos de anime

El medidor superpone el objeto 3D del catálogo al recorte de estudio. Mueve la cámara y el tamaño en pantalla. El grosor, la altura y las demás proporciones del modelo se conservan. Hay siete láminas privadas con el recorte en gris, su calco, el modelo en cian y los tramos etiquetados.

## Láminas y procedencia

| Objeto | Referencia y material | Lámina |
|---|---|---|
| Silla | G0256 · *Kiki’s Delivery Service*, imagen 006, madera con línea y asiento parcialmente cubierto por tela. [Fotograma oficial](https://www.ghibli.jp/gallery/majo006.jpg) | [Abrir](../../../../investigacion/17_referencias_anime/estudios/silla/G0256/lamina.png) |
| Silla | G0254 · *Kiki’s Delivery Service*, imagen 004, silla blanca pintada. [Fotograma oficial](https://www.ghibli.jp/gallery/majo004.jpg) | [Abrir](../../../../investigacion/17_referencias_anime/estudios/silla/G0254/lamina.png) |
| Silla | G0319 · *Arrietty*, imagen 019, silla izquierda con línea y parte tapada. [Fotograma oficial](https://www.ghibli.jp/gallery/karigurashi019.jpg) | [Abrir](../../../../investigacion/17_referencias_anime/estudios/silla/G0319/lamina.png) |
| Mesa | G1129 · *Porco Rosso*, imagen 001, mesa de playa con línea visible. [Fotograma oficial](https://www.ghibli.jp/gallery/porco001.jpg) | [Abrir](../../../../investigacion/17_referencias_anime/estudios/mesa/G1129/lamina.png) |
| Taza | G0267 · *Kiki’s Delivery Service*, imagen 017, taza izquierda. [Fotograma oficial](https://www.ghibli.jp/gallery/majo017.jpg) | [Abrir](../../../../investigacion/17_referencias_anime/estudios/taza/G0267/lamina.png) |
| Taza | G0339A y G0339B · *Arrietty*, imagen 039. Son dos tazas del mismo fotograma. [Fotograma oficial](https://www.ghibli.jp/gallery/karigurashi039.jpg) | [Izquierda](../../../../investigacion/17_referencias_anime/estudios/taza/G0339A/lamina.png) · [Delantera](../../../../investigacion/17_referencias_anime/estudios/taza/G0339B/lamina.png) |

Los recortes y calcos se guardan en la carpeta privada de estudio con su ficha de procedencia. El programa corre en el procesador. El índice T86 carece de entradas etiquetadas como balón, pelota o fútbol. [Reglas de uso](../../../../investigacion/17_referencias_anime/derechos_y_metodo.md) · [Condiciones de Studio Ghibli](https://www.ghibli.jp/info/013344/)

## Cómo leer las medidas

- **Encaje.** La distancia promedia del modelo al calco y del calco al modelo después de recortar el 10 % más lejano de cada lado. La búsqueda prueba varios giros, alturas y distancias, además de ladeo, posición y escala uniforme. Puntos de apoyo elegidos a mano orientan el respaldo y los pies de las sillas. Para las tazas se usan centros aproximados de boca y base, el extremo del asa y un intervalo de inclinación estimado a partir de la abertura. [DECISIÓN DE DISEÑO]
- **Cercanía.** Se comprueba qué proporción de las muestras visibles del modelo cae cerca del calco. Se prueban tolerancias equivalentes al 1,5 %, 2,5 % y 4 % del ancho del objeto, con un mínimo en píxeles. La lámina usa la tolerancia del 2,5 %. Las zonas tapadas identificadas a mano se excluyen del cómputo. Una arista se registra como cubierta desde el 75 % de sus muestras, como sin soporte hasta el 20 % y como parcial entre ambos. [DECISIÓN DE DISEÑO]
- **Línea y pintura.** En las imágenes con tinta se ejecuta el calcador v4 sobre el contraste local. En la silla blanca se detectan fronteras de color. Los segmentos de detalle que se pueden identificar llevan su nombre. Los casos sin pareja visible o cercanos a una arista oculta quedan marcados para revisión. El grosor se calcula sobre el calco y se expresa como ancho aparente. [DECISIÓN DE DISEÑO]
- **Esquinas y uniones.** El radio se estima sobre coordenadas anotadas en la imagen original. Los huecos miden separación aparente de apoyo en las uniones del modelo y la fragmentación cuenta tramos detectados por el calcador. Un fotograma deja abierta la cantidad de movimientos de lápiz que hizo el artista. [DECISIÓN DE DISEÑO]

Los datos por arista, tramo, cámara y zona están en `medidas.json` de cada estudio. El consolidado promedia por objeto y da el tamaño de cada muestra. [Medidas consolidadas](medidas.json) · [Recortes y puntos de apoyo](referencias.json)

## Qué se vio

| Referencia | Error de encaje como porcentaje del ancho | Contorno cercano | Interior cercano |
|---|---:|---:|---:|
| Silla G0256 | 3,7 % | 60,8 % | 31,7 % |
| Silla G0254 | 5,9 % | 34,7 % | 37,8 % |
| Silla G0319 | 7,3 % | 26,0 % | 16,7 % |
| **Media de las tres sillas** | **5,7 %** | **40,5 %** | **28,7 %** |
| Mesa G1129 | 2,7 % | 58,0 % | 100,0 % |
| Taza G0267 | 4,4 % | 65,6 % | 29,7 % |
| Taza G0339A | 2,7 % | 48,9 % | 87,1 % |
| Taza G0339B | 3,0 % | 39,7 % | 85,2 % |
| **Media de las tres tazas** | **3,4 %** | **51,4 %** | **67,3 %** |

[MEDIDO] Los porcentajes cuentan muestras del modelo cerca de un tramo, con las zonas tapadas señaladas fuera del cálculo. En la única mesa, el 100 % interior cubre 387 muestras del modelo y usa una tolerancia de 7,5 px. Al estrechar el recorte donde se acerca la bota cambió el ajuste y la cercanía del contorno pasó de 83 % a 58 %. La lámina final muestra una pata del dibujo desplazada respecto al modelo. La cámara y la cobertura tienen confianza baja en ese caso. [Medidas consolidadas](medidas.json) · [Mesa de Porco Rosso](https://www.ghibli.jp/gallery/porco001.jpg)

- **Distinguir forma y detalle.** En G0256, la cruceta y los travesaños corresponden a piezas de esa silla. En G0254, la abertura y el arabesco se ven por el límite entre colores. Es razonable etiquetar esos detalles antes de medir lo que una arista comparte con el modelo. La confianza es alta para identificar esas piezas en esos recortes. En las tres sillas hubo 68 tramos etiquetados como detalle y 158 sin pareja. En estos últimos quedan mezclados bordes desplazados, cambios de tono y pequeños restos del calco. [Silla con cruceta](https://www.ghibli.jp/gallery/majo006.jpg) · [Silla pintada](https://www.ghibli.jp/gallery/majo004.jpg)
- **Grosor y redondeo para una comparación.** En G0256, la mediana del ancho aparente fue de 3,06 px fuera y 2,50 px dentro, una relación de **1,23×**. Solo una de las tres sillas tuvo suficientes tramos en los dos grupos. Los radios visibles de dos cantos de respaldo fueron **10,3 px y 12,0 px**, equivalentes al **3,4 % y 5,9 %** del ancho de cada silla. Son radios en la imagen y la confianza para aplicarlos a otras sillas es baja. T89 puede probar un contorno algo más firme y un redondeo localizado como opciones de comparación. [G0256](https://www.ghibli.jp/gallery/majo006.jpg) · [G0319](https://www.ghibli.jp/gallery/karigurashi019.jpg)
- **Cambiar las medidas del modelo explicaría parte de lo que se separa.** En las sillas, el promedio de las medianas por zona fue **10,4 %** en asiento, **7,7 %** en patas y **4,7 %** en respaldo. G0256 deja ver cuánto se separa el asiento del nuestro. G0319 combina un modelo más profundo en el encaje y menos información porque parte de la silla está tapada. Los porcentajes sirven para señalar dónde mirar primero cuando se pruebe la v2. La confianza para atribuir cada diferencia a medidas concretas del mueble es baja. [G0256](https://www.ghibli.jp/gallery/majo006.jpg) · [G0319](https://www.ghibli.jp/gallery/karigurashi019.jpg)
- **Interpretar con cuidado las líneas aparentemente omitidas.** En silla, 15 de 20 tramos de contorno cubiertos se sostienen con varios fragmentos extraídos y 5 con uno. En 31 uniones con apoyo suficiente, el hueco aparente medio fue **3,3 %** del ancho. Estos datos describen las salidas del calcador y del encaje. La lectura de omisiones, cantidad de trazos originales o huecos de tinta necesita comparar de cerca cada arista con el fotograma. [Medidas por referencia](medidas.json)
- **Separar boca, cuerpo y asa en la taza.** En *Arrietty* el modelo dibuja la elipse a una altura cercana a la del fotograma. En *Kiki* la boca se ve casi plana y el cuerpo dibujado queda más estrecho que el nuestro en el encaje. El desajuste mediano medio por zona fue **1,4 %** en asa, **2,7 %** en boca y **4,6 %** en cuerpo. Hubo dos fotogramas para tres tazas, así que la confianza es baja como patrón de estilo. [Taza de Kiki](https://www.ghibli.jp/gallery/majo017.jpg) · [Tazas de Arrietty](https://www.ghibli.jp/gallery/karigurashi039.jpg)

## Comprobaciones

- **APROBADA · Regeneración en CPU.** Una ejecución completa produjo siete estudios y 21 PNG válidos. Los identificadores de los 578 segmentos coinciden entre calcos y medidas. Los 12 archivos de entrada comprobados conservaron su SHA-256, incluidos los tres guiones. Abrí las siete láminas. [Salida de verificación](verificacion.txt)
- **FALLIDA · Encaje completo de las sillas.** La superposición deja diferencias visibles en ángulos, contornos y patas, y la identificación de las omisiones queda abierta. El resultado v1 documenta esas diferencias con su imagen y su medida.

## Regeneración

Ejecuta este comando desde la raíz del estudio.

```powershell
python -I herramientas/trazo_medidor_referencia.py
```

El mismo comando admite `--referencia G0256` para repetir un caso. Los modelos salen de los guiones y la geometría del regenerador del catálogo con el director v6. [Herramienta](../../../../herramientas/trazo_medidor_referencia.py)
