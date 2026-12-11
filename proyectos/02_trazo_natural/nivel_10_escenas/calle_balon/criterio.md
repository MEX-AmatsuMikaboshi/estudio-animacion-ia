# T44 · Criterio de la calle y el balón

[DECISIÓN DE DISEÑO] Una calle terciaria residencial, con fachada y ventana sencillas. La sección dibujada suma 2,55 m con 0,15 m de guarnición, 0,55 m de mobiliario, 1,80 m de paso peatonal y 0,05 m de franja de fachada. El desnivel en este tramo corriente es de 0,15 m. El radio superior de 22 mm es una elección visual. [NOM-004-SEDATU-2023, apartado 8.1.1 y tabla 38](https://www.diariooficial.gob.mx/normasOficiales/9421/sedatu/sedatu.html).

[DECISIÓN DE DISEÑO] La puerta cerrada, la tapa circular y el balón de 220,4 mm de diámetro vienen del catálogo. La curva del canto es parte del soporte. Se dibuja una toma general y se acerca el encuadre para ver los contactos. La exposición es en dos a 24 cuadros por segundo. La línea v2 varía de grosor en el borde y lleva juntas más finas en el fondo. Las dos tomas son de 1920 × 1080 y usan tinta acromática sobre blanco.

## Movimiento

[CÁLCULO] En la banqueta y el arroyo, el giro recorre la distancia del centro dividida por el radio. Al pasar al canto, el centro describe un arco a una distancia del eje igual al radio de la guarnición más el radio del balón. La pelota deja el canto cuando la gravedad radial alcanza la aceleración centrípeta y sigue una parábola. Al aterrizar, se ajustan la velocidad horizontal y el giro con un impulso tangencial de rodadura. Se conservan el mismo balón esférico y sus 90 costuras en todo el recorrido. [OpenStax, rodadura](https://openstax.org/books/university-physics-volume-1/pages/11-1-rolling-motion) · [Movimiento de proyectiles](https://openstax.org/books/university-physics-volume-1/pages/4-3-projectile-motion).

[DECISIÓN DE DISEÑO] Se usan una esfera de pared delgada como aproximación para la inercia, gravedad de 9,81 m/s², restitución vertical de 0,54, un umbral de 5 mm para asentar la pelota y resistencia a la rodadura efectiva elegida para el ritmo. La pelota ya entra en movimiento. La acción permanece en el mismo lado del eje y deja tiempo al reposo final. [Tiempo y espaciado del Nivel 5](../../../../investigacion/14_trazo_natural/movimiento/como_se_anima.md) · [Criterio de la pelota que rebota](../../nivel_5_movimiento/pelota_rebota/criterio.md).

## Pruebas fijadas antes del render

- Medir la distancia de la esfera al perfil triangulado de la guarnición y a los dos suelos en pasos como máximo de 1/480 s, además de cada comienzo y final de fase y las cimas. Tolerancia de penetración de 0,01 mm y de apoyo de 0,10 mm para la discretización del canto.
- Medir las holguras del balón respecto a la tapa, la fachada, la puerta y el bote. Verificar pie de fachada, marco de puerta, pavimentos y tapa. El relieve de la tapa puede sobresalir lo que da el catálogo.
- Comparar la distancia y el giro en los tres tramos apoyados. Exigir un error de deslizamiento de 0,01 mm o menos entre muestras consecutivas. Medir velocidades, alturas decrecientes y reposo al final.
- Exigir cero desacuerdos de visibilidad. Comprobar el PNG, la tira decodificada y el formato, la cadencia y la crominancia del MP4. Mirar la lectura de la guarnición y sus contactos.
- Registrar la comparación diagnóstica de líneas con trazos humanos si hay muestra comparable. El juicio de naturalidad del movimiento queda pendiente si no existe una referencia equivalente.
