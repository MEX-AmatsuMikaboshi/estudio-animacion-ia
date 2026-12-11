# Peso en movimiento · T47

Tres pruebas de línea v2 en blanco y negro. Los videos están a 1920 × 1080, con 12 dibujos por segundo y dos cuadros por dibujo. Las tiras reúnen ocho dibujos de cada video.

## Lo que se ve

| Plano | Acción y resultado medido | Archivos |
|---|---|---|
| Almohada | Se ensancha contra el colchón. Aparecen pliegues finos alrededor del golpe, la almohada rebota unos 26 mm y se asienta. [MEDIDO] El colchón baja hasta 45 mm y queda 11 mm hundido. La envolvente de la almohada conserva su volumen dentro del error numérico. | [Video](almohada/almohada.mp4), [tira](almohada/tira.png), [medidas](almohada/medidas.json) |
| Libro y papel | El libro golpea rápido, marca el cojín y permanece ahí. La hoja oscila de lado a lado y se aplana al posarse. [MEDIDO] Desde 420 mm, el libro tarda 0,31 s y la hoja 1,98 s. El libro hunde el cojín 58 mm en el golpe y 42 mm al final. | [Video](libro_y_papel/libro_y_papel.mp4), [tira](libro_y_papel/tira.png), [medidas](libro_y_papel/medidas.json) |
| Cortina | El borde de arriba queda fijo y la ráfaga empuja el resto del paño en dos pulsos. El dobladillo se aleja y vuelve con los pliegues. [MEDIDO] Avanza 295,1 mm, levanta hasta 87,2 mm y conserva una separación mínima de 51 mm con el marco, sin contar el carril que la sostiene. La mayor variación de longitud transversal fue 0,000075 %. | [Video](cortina/cortina.mp4), [tira](cortina/tira.png), [medidas](cortina/medidas.json) |

[DECISIÓN DE DISEÑO] La altura, los tiempos, los hundimientos y el ritmo de la ráfaga se eligieron para que el movimiento se lea en línea. El aplastamiento conserva el volumen aparente, como en la pelota del primer principio de la guía de Disney. El aleteo de la hoja toma como referencia las oscilaciones estudiadas por Andersen, Pesavento y Wang. Las caídas se construyeron con poses interpoladas. [Guía de Disney, p. 12](http://a.dolimg.com/media/en-US/disneyeducationalproductions/noma/pdf/DE1775_NOMA_TG.pdf#page=12) · [Ejemplar guardado, p. 12](../../../investigacion/12_revision_01_02/comprobaciones_codex/DE1775_NOMA_TG.pdf#page=12) · [Andersen, Pesavento y Wang, 2005](https://doi.org/10.1017/S0022112005005847).

Para el paño usé como referencia visual el dibujo de cortinas del Met. Sus pliegues tienen distintas longitudes y se acercan entre sí donde la tela se recoge. [DECISIÓN DE DISEÑO] En la prueba se usan diez ajustes de posición por instante para conservar la longitud de los tramos verticales y horizontales. [Dibujo humano de dominio público, The Met, 38.37.237](https://www.metmuseum.org/art/collection/search/386998).

## Comprobaciones

- **Contacto, APROBADA.** [MEDIDO] 670 instantes de la almohada, 775 del libro y el papel y 869 de la cortina, muestreados a 240 Hz más las poses clave. Se comprobaron los límites del objeto y el área de apoyo en cada contacto. En la cortina, la orientación de los triángulos y el contorno en la proyección frontal descartan cruces propios en los instantes medidos. Hubo cero penetraciones en los apoyos y el marco modelados.
- **Video, APROBADA.** Se decodificaron y verificaron 68, 78 y 88 cuadros, todos con gris neutro. Los pares son idénticos. La comparación de los dos métodos de visibilidad dio cero desacuerdos en las tres secuencias. Revisé personalmente las tres tiras.
- **Reconocimiento del metal, FALLIDA.** [MEDIDO] Se mantuvo la cámara y se repitió una vez la primera pregunta de T46, con semilla 46013 y Gemma 4 en CPU. La chapa de 2,7 mm tiene un doblez real y cuatro tornillos con cruz. El enganche y la diferencia de canto se ven en la lámina. El modelo escribió «vidrio». En esa misma lectura, la versión anterior había dado «dudoso». La lectura visual del usuario queda pendiente. [Comparación](metal/antes_y_despues.png) · [Respuesta literal](metal/lectura.json).

## Regeneración

Desde la raíz del estudio. Cada comando de video genera su tira y sus medidas, en lotes sucesivos de hasta 12 dibujos. Toda la tinta y la consulta se ejecutan en CPU.

```powershell
$p='proyectos/02_trazo_natural/nivel_12_peso_en_movimiento'
python -I -B -X utf8 "$p/generar.py" almohada
python -I -B -X utf8 "$p/generar.py" libro_y_papel
python -I -B -X utf8 "$p/generar.py" cortina
python -I -B -X utf8 "$p/metal.py"
python -I -B -X utf8 herramientas/trazo_vigilante.py --csv "$p/metal/vigilante.csv" --max-minutos 5 --max-ram-gb 8 -- python -I -B -X utf8 "$p/leer_metal.py"
```

La consulta guarda el texto literal y se detiene si ya existe el registro de esta vuelta.
