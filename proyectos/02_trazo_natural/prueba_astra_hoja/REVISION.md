# Revisión de los dibujos

Las numeraciones empiezan en cero. Las observaciones son juicios de dibujo [DECISIÓN DE DISEÑO]. Los desplazamientos salen de los CSV [CÁLCULO]. Para cada revisión se decodifica el MP4 local en el procesador, a un dibujo por cuadro, y se leen en orden los recortes consecutivos además de la tira espaciada.

## v1 · antes de corregir

**FALLIDA** para el ritmo y el apoyo. [Tira](tira_v1.png) y secuencia 0–107.

- Los cambios de dirección en 22, 39 y 56 tienen la misma cadencia. Se vuelve al mismo sitio con la misma curva de cuenco. El canto corto permanece recto y el papel parece una ficha.
- En 63 el extremo izquierdo ya roza. El centro pasa de x = 1096 a 899 px después del roce. Se aplana y sigue patinando. Al final quedan cuatro rectas tensas.
- El zoclo pasa por una punta del cuaderno superior y hay pequeños bucles en los lomos. Falta aire sobre la primera subida del borde.

Próxima prueba. Variar los empujes, dejar que el papel gire en profundidad y que el arco dependa de la velocidad y del cambio de rumbo. Frenar al empezar el apoyo y conservar una punta con algo de memoria. Separar las líneas del fondo.

## v2 · antes de corregir

**APROBADA** la distinción entre pasadas, **FALLIDA** la continuidad del canto y el último apoyo. [Tira](tira_v2.png) y secuencia 0–111, con ampliaciones de ambas vueltas y del final.

- En 19–26 el centro sube levemente mientras la punta se vuelve. La ramita permite reconocer qué cara se ve. Entre 10 y 25 cuesta ver cuánto papel hay, pues se queda reducido a una cinta.
- De cerca hay interrupciones del borde en 21 y 54. La prueba de profundidad tapa parte de la misma línea en ángulos rasantes.
- En 85–87 casi todo el papel llega de golpe. El borde izquierdo se endereza y el dibujo parece flotar sobre el piso. El suelo carece de líneas de contacto.

Próxima prueba. Dar más cara al primer planeo, cerrar la silueta aun al ver un canto muy delgado y conservar más arco hasta el primer toque. Dejar que la última esquina suba un poco y ceda después del resto. Dar peso al contacto con dos o tres trazos cortos.

## v3 · antes de cerrar

**APROBADA** la lectura del apoyo por partes. **FALLIDA** la variedad del ritmo en los planeos largos. [Tira](tira_v3.png), secuencia 0–121 y detalle continuo 49–54 y 65–70.

- En 21 se conserva cara. En 50–53 se ve pasar la punta por delante sin el corte de v2. Se reconoce la vuelta por la desaparición y el regreso de la ramita.
- El primer apoyo se produce en 82. El extremo izquierdo todavía está doblado en 88. Las líneas de contacto ayudan a leer el suelo.
- Los tres planeos largos alcanzan velocidades horizontales demasiado parecidas. El segundo cambio de cara es más brusco de lo que buscaba. Las esquinas siguen siendo duras y una tabla del piso pasa casi pegada al borde apoyado.

Para la final. Variar la aceleración dentro de cada pasada y recortar algo el vuelo, manteniendo la pausa del primer viraje. Distribuir mejor el cambio de inclinación, suavizar las puntas y retirar la junta del piso de la zona de apoyo.

## Final y servilleta

**APROBADA** la revisión de los dibujos en orden. Vi la [tira final](tira_final.png), los cuadros 0–113 de la hoja y los 0–137 de la [servilleta](tira_servilleta.png) en secuencias consecutivas extraídas de los MP4. Volví a pasar el contacto de la hoja del 72 al 89, dibujo a dibujo. **NO EJECUTADA** la valoración humana a velocidad normal.

- En el primer viraje (18–23) la punta se levanta y el centro gana unos 13 mm de altura en el modelo [CÁLCULO]. Entre 48 y 61 se ve el dorso y vuelve la cara de la ramita. El paso por el canto es breve. En las dos tomas se repite el orden de los virajes.
- En 75 toca la zona del borde cercano que queda a la derecha del centro. La punta con la ramita aún queda algo levantada. En 80 la punta izquierda del fondo sigue en el aire. En 84 ya bajó casi toda y queda el pequeño retorno de la derecha. El extremo cercano se endereza bastante al apoyarse.
- **FALLIDA** la prueba de relleno en v2. Al ampliar 55 y 56 confirmé los huecos. **APROBADA** en v3 y en ambas tomas finales. [DECISIÓN DE DISEÑO] Se busca un interior cerrado de al menos 2 000 píxeles, por encima del tamaño de los detalles de tinta. Sirve para localizar cortes grandes. No descarta cada defecto pequeño de trazo.
- **APROBADA** la reutilización con dos materiales. [CÁLCULO] El primer apoyo cambia del cuadro 75 al 95 y el recorrido entre los dos extremos horizontales pasa de 536 a 389 píxeles. Al probar por separado solo el tamaño, solo la masa y solo la rigidez, las tres variantes dieron recorridos distintos. [Mediciones](comprobaciones.json).
- **APROBADA** la repetición local con el comando de [RESULTADO](RESULTADO.md). Comparé las huellas SHA-256 de los cinco videos, las cinco tiras y las cinco tablas con las de la [segunda ejecución](repeticion_20261211_174820_760809/). Coincidieron los 15 archivos.

### Cómo reutilizarlo

En [caida.py](caida.py), la función `movimiento(datos, tamano_mm, peso_g, rigidez)` recibe el contenido de [movimiento.json](movimiento.json), dos medidas en milímetros (lado horizontal y fondo), el peso en gramos y una rigidez relativa. Devuelve una superficie de 61 × 85 puntos en cada cuadro de acción. El reposo se prolonga en [generar.py](generar.py). La marca, el ribete y el fondo se dibujan en [tinta.py](tinta.py).

[DECISIÓN DE DISEÑO] La carta usa (279,4 × 215,9 mm, 4,825 g, rigidez 1) y la servilleta (244 × 244 mm, 1,97 g, rigidez 0,19). El tiempo está dirigido para esta cámara. Las pasadas del archivo de datos indican cuánto empuja el aire, a qué orientación tiende la lámina y cuánto se alivia la caída en un viraje. Se calcula el avance en pasos pequeños y se limita cuánto se estiran los bordes. La servilleta conserva el mismo orden de impulsos, con más pliegues y menos recorrido lateral.

[CÁLCULO] La [tabla de la hoja](final.csv) y la [de la servilleta](servilleta.csv) incluyen posición, fracción apoyada y altura de las cuatro esquinas. Las columnas de guía describen el movimiento que se pide al modelo. La superficie ya doblada determina la posición visible. El ajuste de longitud es aproximado. La mayor desviación local entre vecinos horizontales o verticales fue de 1,16 % para la hoja y 2,31 % para la servilleta. [SIN VERIFICAR] Correspondencia con las propiedades físicas exactas de productos comerciales.

Para repetir la comprobación desde esta carpeta se usa `python -B -X utf8 comprobar.py`. Requiere además SciPy para la prueba de relleno. Lee las entregas de esta carpeta sin modificarlas.
