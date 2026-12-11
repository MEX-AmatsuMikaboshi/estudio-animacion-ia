# T45 · Materiales y peso

[Cama de antes y después](cama_antes_y_despues.png) · [Recámara comparada](recamara_antes_y_despues.png) · [Video de la recámara](recamara.mp4)

[Madera, metal, vidrio y tapizado](materiales.png) · [Tela fina y gruesa](telas.png) · [Cojín con y sin carga](cojin.png) · [Investigación y referencias](../../../investigacion/14_trazo_natural/materiales_y_peso/fuentes.md)

## Qué cambió

- **Cama.** Las dos vistas mantienen la cámara y el estilo de tinta. El dobladillo baja por el pie y se ondula en el costado. Las almohadas tienen caras más bajas y abultadas, apoyan en el colchón y llegan hasta la cabecera. El colchón se ensancha entre las costuras y las orillas. En el plano general sólo asoma parte del colchón porque la cobija lo cubre.
- **Muestrario.** La madera se lee por las vetas. El vidrio deja ver los cantos posteriores y el tapizado tiene una costura cerca del borde. El brillo del metal es la señal más tenue. La tela gruesa se distingue por el dobladillo ancho y por pliegues más espaciados. Ambas telas conservan una caída parecida. El peso sobre el cojín se sugiere juntando la base del bloque con el hundimiento y abriendo unos pocos pliegues hacia afuera.
- **Recámara.** El cajón queda cerrado, con el frente levemente metido. La cubierta del buró alinea con sus costados. La base abraza la parte baja del colchón. La silla tiene el asiento redondeado, los barrotes ajustados y un travesaño discreto debajo del asiento.

## Cómo se construyó

[DECISIÓN DE DISEÑO] La cobija y los manteles son redes de una sola capa. Se soltaron con gravedad en CPU y parte de la superficie quedó sujeta para representar el agarre de la tela sobre su apoyo. Las primeras pruebas revelaron caras que cortaban sólidos y pliegues que se atravesaban entre sí. La caída final conserva la simulación y corrige esos cruces con una guía horizontal y un ajuste de tensión. El contraste entre las dos telas combina flexión, arrugas iniciales y ancho de dobladillo. Las almohadas, el colchón y el cojín bajo carga usan perfiles diseñados. Los parámetros sirven para dirigir el dibujo. La simulación de materiales reales y las colisiones durante toda la caída quedan **NO EJECUTADAS**.

## Medidas y alcance

| Prueba | Estado | [MEDIDO] |
|---|---|---|
| Cobija en las dos camas | APROBADA para contacto en la pose final | 1 122 nodos y 2 112 triángulos por cobija. El recorte contra las envolventes de las piezas detectó 0 caras interiores. La comprobación entre caras de la tela detectó 0 cruces propios. La menor cota de separación entre muestras y sólidos fue 1,20 mm. El punto más bajo queda unos 36 cm por debajo de la superficie del colchón. |
| Almohadas y colchón | APROBADA para apoyos y cambios de perfil | Alturas de las almohadas de 92,0 y 100,8 mm frente a 126 mm del modelo anterior. Las dos apoyan en el colchón y tocan la cabecera dentro de la tolerancia numérica. El costado del colchón sobresale 10 mm por lado respecto de la costura superior. |
| Telas de la mesa | APROBADA para contacto en la pose final | La fina cae 201,5 mm y la gruesa 185,5 mm bajo el tablero. Cada malla tiene 529 nodos. Ambas registran 0 cruces propios y 0 caras dentro de la mesa. La menor cota de separación muestreada fue de 1,20 mm. |
| Cojín y carga | APROBADA para apoyo y cambio de forma | El centro baja de 95 a 63 mm y el ancho pasa de 380 a 398 mm. Error de apoyo de 0 mm a la precisión indicada. |
| Base y buró | APROBADA para encaje | El colchón entra 28 mm entre los lados, deja 7 mm a cada costado y 5,04 mm a los pies. El cajón queda a 0 mm de apertura, con frente metido 2 mm y cubierta alineada con error de 0 mm. |
| Recámara en video | APROBADA para formato, apoyo y visibilidad | 64 cuadros de 1920 × 1080 a 24 fps, 32 pares idénticos y crominancia neutra. Error máximo de apoyo de 0 mm. Hubo 0 desacuerdos en 10 404 852 comprobaciones de visibilidad. Se inspeccionaron el primer dibujo, el central y el último, decodificados del video. |
| Naturalidad y lectura de materiales | NO EJECUTADA como examen | Se compararon las imágenes a simple vista con las referencias de entintado y pliegues. Queda pendiente saber qué materiales se reconocen sin rótulo. |

La cota de separación usa muestras dentro de cada triángulo y planos que envuelven cada sólido. El recorte completo de las caras contra esos planos revisa los cruces aunque queden entre muestras. Los casos de esta vuelta alcanzan hasta un 22 % de estiramiento local. El muestrario está calibrado para comparar dibujos y sus mediciones describen esos modelos.

## Regeneración

Desde la raíz del estudio, ejecutar un comando a la vez. Cada uno guarda las imágenes y sus mediciones.

~~~powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_11_materiales/cama.py
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_11_materiales/muestrario.py
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_11_materiales/recamara.py
~~~

Datos en [medidas_cama.json](medidas_cama.json), [tinta_cama.json](tinta_cama.json), [medidas_muestrario.json](medidas_muestrario.json) y [medidas_recamara.json](medidas_recamara.json).
