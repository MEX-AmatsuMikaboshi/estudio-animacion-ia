# T34 · Propuesta de cámara para el director

[DECISIÓN DE DISEÑO] El director recibe el guion de escena y un inventario de objetos con sus posiciones. Entrega una lista de planos y un guion gráfico breve. Cada plano consulta el mismo reloj de escena. El director v6 sigue enviando las líneas visibles a la mano.

1. **Señalar los momentos que cambian la historia.** Para la taza son el deslizamiento, la pérdida de apoyo, el primer golpe y el reposo. Buscar en los datos cuál es el cuadro de cada momento.
2. **Asignar un propósito visible a cada plano.** Guardar un sujeto y una acción prioritaria. Decidir cuánto contexto se necesita. Incluir en el layout los bordes, apoyos y posibles objetos que puedan tapar algo.
3. **Fijar las cámaras.** Guardar ojo, punto de mira, inclinación del marco si se usa, ancho y alto del cuadro y campo horizontal en grados. Un movimiento lleva valores de inicio y fin o puntos con el cuadro correspondiente. Registrar el eje de acción junto con el lado elegido de la cámara. [CÁLCULO] Con un ancho de imagen de \(w\) píxeles y campo horizontal \(a\), la focal de proyección es \(w/(2\tan(a/2))\) píxeles.
4. **Fijar cortes y exposición.** Guardar el cuadro inicial incluido y el final excluido. Contar el tiempo con esos cuadros. Para esta escena, se expone cada dibujo dos cuadros a 24 por segundo. El cuadro de corte pertenece a la cámara entrante. Los cortes conservan el reloj y la pose física.
5. **Enseñar la composición antes de acabar.** Dibujar los cuadros clave con la mano. Mostrar el antes y el después de cada corte en una tira y revisar si el movimiento, la posición del sujeto y el punto de atención se leen. Después añadir color y exportar. El examen técnico comprueba rango, continuidad, encuadre y oclusión. La lectura del corte se evalúa viendo la secuencia.

## Desglose de la caída

Los tiempos de exposición corresponden a cuadros de video a 24 por segundo.

| Plano | Cuadros y duración | Cámara y foco narrativo |
|---|---|---|
| **01 General** | 0–17, 0,75 s | Picado suave. La mesa establece el espacio, el libro sitúa la escala y la taza inicia el deslizamiento. |
| **02 Medio** | 18–43, 1,08 s | Cámara fija del mismo lado. Entran el borde de la mesa y la trayectoria de caída. El corte llega con la taza en movimiento. |
| **03 Detalle** | 44–81, 1,58 s | Cámara baja del mismo lado. El primer dibujo muestra el golpe y quedan espacio y tiempo para ver el rebote, la rodada y el reposo. |

Los valores reproducibles de las cámaras y la selección de viñetas se guardan con la prueba en [planos.json](../../../proyectos/02_trazo_natural/nivel_7_cine/taza_tres_planos/planos.json).
