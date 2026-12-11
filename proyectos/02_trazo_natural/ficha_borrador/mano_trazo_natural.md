---
id: trazo.mano_natural
titulo: La mano y el trazo natural
tipo: procedimiento
etapa: diseno
roles: [dibujante, revisor]
nivel: fundamento
estado: borrador
relaciones:
  - se_relaciona_con: trazo.construccion_3d
etiquetas: [trazo, ritmo, presión, dibujo, ejercicios]
fuentes: [Brookes ISBN 978-0-87477-827-4, "Flash y Hogan DOI 10.1523/JNEUROSCI.05-07-01688.1985", "Lacquaniti et al. DOI 10.1016/0001-6918(83)90027-6", "Plamondon y Djioua DOI 10.1016/j.humov.2006.07.004", "Fitts DOI 10.1037/h0055392", "Ha y Eck arXiv 1704.03477", Google Creative Lab Quick Draw, "Gryaditskaya et al. DOI 10.1145/3355089.3356533"]
---

# La mano y el trazo natural

La mano recibe un camino y aprende cómo recorrerlo punto por punto. La guía sostiene la forma. El trazo aprendido aporta el ritmo, las pequeñas desviaciones y la manera de entrar y salir. El planeador decide por separado el orden, el sentido y las pausas entre trazos. [DECISIÓN DE DISEÑO] [T01, fuentes del método](../../../investigacion/14_trazo_natural/fuentes.md) · [Implementación de la mano inicial](../../../herramientas/trazo_mano.py).

## Cómo se mueve la mano

- **Deja variar la velocidad durante el trazo.** En movimientos sencillos de un punto a otro, Flash y Hogan observaron un perfil de velocidad con un pico central. En sus movimientos curvos, ese perfil de un solo pico podía cambiar. Plamondon y Djioua describen modelos para movimientos rápidos de escritura que permiten combinar impulsos. Los dos trabajos sirven de referencia al diseñar una comparación por reglas. [Flash y Hogan, 1985, p. 1688](https://graphics.cs.cmu.edu/nsp/course/15-464/Fall05/papers/flashHogan.pdf#page=1) · [Plamondon y Djioua, 2006](https://www.sciencedirect.com/science/article/abs/pii/S0167945706000613).
- **Mide cuánto frena en curvas y esquinas.** Lacquaniti, Terzuolo y Viviani relacionaron la velocidad con la curvatura local al dibujar. [MEDIDO] En Quick, Draw!, las esquinas detectadas de cuadrados, triángulos, hexágonos y estrellas se recorrieron a medianas entre el 12 % y el 16 % de la velocidad mediana de sus propios trazos. La cifra depende de cómo se detecta una esquina. Úsala para comparar distribuciones de la misma figura. [Lacquaniti et al., 1983](https://www.sciencedirect.com/science/article/pii/0001691883900276) · [T02, medidas por figura](../nivel_0_datos/medidas_humanas.json).
- **Permite que un cierre quede corto o se pase.** [MEDIDO] En los trazos que el programa identificó como vueltas en la categoría de círculos de Quick, Draw!, la distancia mediana entre las puntas fue del 9,3 % del lado mayor del dibujo y el 59,3 % recorrió más de una vuelta. En la mezcla de categorías, la velocidad relativa mediana del último tramo fue 0,38 en los trazos que vuelven a su inicio y 0,23 en los abiertos, con 1 como velocidad media de cada trazo. La tarea de apuntar a una diana de Fitts aporta una referencia para movimientos dirigidos a un blanco. El diagnóstico de los cierres rápidos se toma de nuestra muestra. [Fitts, 1954](https://pubmed.ncbi.nlm.nih.gov/13174710/) · [T02, R7 y R8](../nivel_0_datos/NOTAS.md) · [Definición de vuelta en el programa](../../../herramientas/trazo_medidas.py).
- **Varía el arranque, el sentido y la pausa.** [MEDIDO] Cerca del 84 % de las vueltas analizadas en la categoría de círculos iban en sentido antihorario. En la muestra mezclada, la mitad central de las pausas entre trazos quedó entre 307 y 749 ms. En el grupo de referencia de OpenSketch, la mediana de la pausa fue 886 ms. Conserva las distribuciones por tipo de dibujo y usa otra referencia si cambia el ejercicio. [T02, R10 y R13](../nivel_0_datos/medidas_humanas.json) · [T15, pausas del grupo de referencia de OpenSketch](../director/habitos_disenadores.json).

![Velocidad media e intervalo central de los trazos de Quick, Draw! por décimo del tiempo](ritmo_quickdraw.png)

[MEDIDO] En 27 096 trazos de la muestra mezclada, la velocidad media de cada tramo empieza en 0,74, alcanza 1,27 cerca de la mitad y termina en 0,47. La franja muestra la variación entre trazos. El gráfico se genera desde la raíz del estudio con `python -I proyectos/02_trazo_natural/ficha_borrador/graficar_ritmo.py`. [T02, perfil R1 con medias y cuartiles](../nivel_0_datos/medidas_humanas.json).

## Qué tomar de cada conjunto de dibujos

| Datos | Regla para el estudio | Evidencia |
|---|---|---|
| Quick, Draw!, garabatos rápidos en pantalla | Aprender posiciones y tiempos para ejercicios básicos. Usar el ritmo y las irregularidades medibles como referencia del tipo de dibujo. | Google Creative Lab publica el formato original con coordenadas y tiempos bajo CC BY 4.0. [Datos originales](https://github.com/googlecreativelab/quickdraw-dataset) · [T02, preparación de los datos](../nivel_0_datos/NOTAS.md). |
| OpenSketch, bocetos de diseño con tableta | Usar las etiquetas para distinguir construcción y contorno, y la presión como referencia al afinar las puntas. | [MEDIDO] En 838 posibles uniones de los bocetos de presentación de los seis profesionales, la presión mediana fue el 52 % al empezar y el 59 % al terminar respecto del interior de cada trazo. El cruce de las puntas se estima con un programa. Los autores publicaron el conjunto bajo CC0. [Artículo de OpenSketch, primera página](https://repo-sam.inria.fr/d3/OpenSketch/Gryaditskaya_OpenSketch_AuthorsVersion.pdf#page=1) · [T11, medición y programa](../nivel_4_3d/uniones/RESULTADO.md). |

**Irregularidad fina.** [MEDIDO] El análisis de Quick, Draw! obtuvo un desvío mediano del 1,34 % del tamaño del dibujo respecto de la versión suavizada. Su muestreo irregular y sus coordenadas en píxeles limitan lo que puede decir sobre el temblor físico. [DECISIÓN DE DISEÑO] Aprende la irregularidad presente en el dato y mide el resultado antes de añadir una oscilación artificial. El ajuste fino del acabado con lápiz o pincel del dibujo del estudio queda [SIN VERIFICAR] [DATO NO VERIFICADO]. [T02, R5 y límites de medición](../nivel_0_datos/NOTAS.md).

## Procedimiento

1. **Empieza por rectas, curvas y cambios de dirección.** Pasa después a contornos cerrados y a la unión de figuras. Brookes usa elementos básicos de contorno en su lección inicial. El orden de los ejercicios de la escuela es una [DECISIÓN DE DISEÑO]. [Brookes, lección 1, ISBN 978-0-87477-827-4](https://penguinrandomhousehighereducation.com/book/?isbn=9780874778274) · [T01, currículo](../../../investigacion/14_trazo_natural/curriculo_propuesto.md).
2. **Entrena con pares de guía y trazo humano.** Suaviza un trazo de práctica y toma puntos a distancias iguales para construir su guía. Guarda como objetivo el recorrido original con sus tiempos. Genera varias repeticiones de una misma guía para verificar que la forma se conserva y que las variaciones se parecen a las de la muestra humana. [DECISIÓN DE DISEÑO] *Sketch-rnn* aporta un precedente para representar trazos como secuencias. El condicionamiento por una guía es del estudio. [Ha y Eck, 2017](https://arxiv.org/abs/1704.03477) · [T05, código de preparación y generación](../../../herramientas/trazo_mano.py).
3. **Comprueba forma, ritmo y parecido por separado.** Revisa distancia a la guía, velocidad, giros, arranques, cierres y pausas. Reentrena el juez con ejemplos de la mano vigente y reserva personas o dibujos para la prueba. Mezcla ejemplos de contenido parecido en una hoja sin rótulos y guarda su clave. [DECISIÓN DE DISEÑO] El criterio del juez en estos exámenes es ≤ 60 %. [T15, criterio previo](../nivel_4_3d/elipse_caja/criterio.md) · [Medidas de naturalidad](../../../herramientas/trazo_naturalidad.py).
4. **Revisa cómo se grabaron los datos de ambos grupos.** [MEDIDO] En T08, copiar un umbral de grabación de 5 px para la mano y reentrenar el juez llevó el acierto de 74,2 % a 68,1 %. El juez siguió FALLIDO. En T15, la mano v15 c3, entrenada desde cero con OpenSketch, dio una mediana de 16 puntos por trazo en desarrollo frente a 42 del grupo de control. Su examen dio 86,4/100 en las medidas de movimiento y 87,0 % en el juez, también FALLIDO. Registra estas diferencias antes de atribuir el resultado a un solo rasgo. [T08, ensayo de grabación](../nivel_3_rasgos/examen_intento4/RESULTADO.md) · [T15, examen y diagnóstico](../nivel_4_3d/elipse_caja/examen_intento4/RESULTADO.md).

## Para el agente

- SI la guía pierde una esquina o una figura deja de cerrar ENTONCES mide el desvío y revisa ese ejercicio antes de sumar variación. [DECISIÓN DE DISEÑO] [T15, control de forma](../nivel_4_3d/elipse_caja/criterio.md).
- SI una versión obtiene buena naturalidad y el juez la separa ENTONCES conserva los dos resultados y compara los puntos grabados y las pistas de la hoja a ciegas. [MEDIDO] [T15, intento 4](../nivel_4_3d/elipse_caja/examen_intento4/RESULTADO.md).
- SI el movimiento se mantiene y la unión se ve oscura ENTONCES comprueba la tinta del pincel y la cobertura cerca de la guía. [MEDIDO] [T11, comparación visual y numérica](../nivel_4_3d/uniones/RESULTADO.md).
