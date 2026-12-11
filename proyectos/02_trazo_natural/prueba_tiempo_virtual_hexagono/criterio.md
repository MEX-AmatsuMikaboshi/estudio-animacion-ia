# T11 · Recuperar el instante del giro

[DECISIÓN DE DISEÑO] Comparar los 32 pares completos de la ronda de frenado, con los mismos 205 giros humanos de referencia. Para aislar el tiempo, usar la trayectoria posterior a la retirada, su centro proyectado y las mismas tres franjas en ambas mediciones del giro posterior. Los valores de la versión con el punto sirven como referencia histórica con su propia trayectoria. [Método anterior](../prueba_frenado_hexagono_10px/criterio.md).

- Proyectar el punto retirado sobre el tramo que une a sus vecinos. Conservar su tiempo original en esa posición mediante una marca virtual. Interpolar el movimiento a cada lado de la marca y conservar cada instante vecino. Registrar la fracción de proyección, si cae en un extremo y la duración de la pausa virtual que produce la coincidencia. Usar la misma regla de fronteras de franjas de la ronda anterior.
- Medir la velocidad del centro respecto a los lados. Informar la mediana, los cambios pareados agrupados por dibujo y los casos en que colocar la marca acelera el centro.
- Verificar el recuento de pasos cortos con la salida del juez fijo en CPU. La marca describe el tiempo entre puntos del mismo recorrido. Solo los puntos existentes entran al recuento y al juez.
- [DECISIÓN DE DISEÑO] Considerar el frenado recuperado si la mediana con marca es como máximo 0,72×, baja frente a la retirada sola y conserva la reducción de pasos cortos respecto a la versión con el punto. El 0,72× deja 0,02× de margen respecto al 0,70× redondeado de la medición anterior. Es un criterio de esta comparación en validación.

Examen formal y revisión externa fuera del alcance de esta vuelta.
