# T24 · Qué se comprueba en las escenas

La pelota tiene una marca fija en la superficie para que se pueda ver que rueda. Su centro conserva la altura de su radio sobre el piso, avanza a pasos iguales y el giro en radianes corresponde a la distancia recorrida dividida por el radio. [CÁLCULO]

La cámara fija registra 97 cuadros a 12 por segundo, con un encuadre que incluye todo el recorrido. [DECISIÓN DE DISEÑO] Debe verse la pelota al comienzo y al final. Tiene que ocultarse por completo durante al menos tres cuadros consecutivos y volver a verse por el otro lado. La posición proyectada del centro debe avanzar siempre a la derecha con saltos de hasta 6 px. Para el primer cuadro totalmente oculto y el primero que vuelve visible, acepto una diferencia de un cuadro entre el recorte geométrico y la tinta, por los fragmentos menores a un píxel.

En cada cuadro, el resultado de los rayos debe coincidir con un cálculo por caras proyectadas. La marca de la pelota solo queda firme donde mira a la cámara y está libre. Compruebo también que ningún píxel de la pelota quede dentro de la máscara de la caja cuando la caja esté delante. El margen al tomar muestras se aplica igual en ambos cálculos. En los cuadros completamente ocultos, la imagen debe corresponder al dibujo de la caja.

La segunda prueba sigue el mismo trayecto con la cámara orbitando. La geometría decide si la pelota está delante o detrás de la caja en cada cuadro. Para la mesa con el libro y la taza, los tres objetos conservan sus apoyos y su forma en una vuelta de 360°. En ambas escenas se contrasta la visibilidad de las líneas con un segundo cálculo de profundidad a lo largo de todo el video. [DECISIÓN DE DISEÑO]
