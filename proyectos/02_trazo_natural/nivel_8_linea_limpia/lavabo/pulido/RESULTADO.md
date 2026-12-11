# T36 · Pulido del caño y diagnóstico del juez

[Detalle pulido](detalle.png) · [Comparación con boceto](boceto_y_linea.png) · [Giro pulido a 1080p](giro_limpio.mp4) · [Tira de ocho cuadros](tira.png)

En la vista de la boquilla, el borde interior del caño vuelve a leerse de un solo trazo. El recorte de una punta afectaba también a otro tramo de la misma curva cuando pasaba muy cerca. Ahora el recorte actúa en el tramo que llega a esa punta. El mismo control de profundidad recorta la tinta cuando otra pieza queda delante.

| Prueba | Resultado |
|---|---|
| Continuidad en seis vistas | **APROBADA.** [MEDIDO] Los cortes de tinta de 2 px o más bajaron de 6 a 0 en la línea limpia. |
| Continuidad en el giro | **APROBADA.** [MEDIDO] Los cortes bajaron de 77 a 0 en 110 dibujos. Ambos giros regresan al primer dibujo, píxel por píxel antes de codificar. |
| Visibilidad y detalle | **APROBADA.** [MEDIDO] Cero desacuerdos en 4 806 114 comparaciones. La barra de 2,4 mm se distingue en 51 de los 110 cuadros decodificados y la boquilla en 100. |
| Juez de sólidos, diagnóstico | **[MEDIDO]** Sobre 470 pares, etiquetó como humano el boceto en 58 casos (12,3 %) y la tinta en 174 (37,0 %). |

El juez compara el recorrido dibujado por la mano con su proyección sobre la línea limpia, usando los tiempos del boceto en ambos. Así se puede estimar cómo responde al cambio de forma. Un examen de naturalidad para el acabado necesitaría trazos humanos del mismo tipo y tiempos registrados al entintar. Queda **NO EJECUTADO** en esta prueba.

Desde la raíz del estudio, en CPU:

```powershell
python -I -B proyectos/02_trazo_natural/nivel_8_linea_limpia/lavabo/generar.py --pulir-cano
python -I -B proyectos/02_trazo_natural/nivel_8_linea_limpia/lavabo/juez_diagnostico.py --pulir-cano
```

[Medidas del pulido](medidas.json) · [Pares y resultados del juez](juez_diagnostico.json) · [Informe inicial](../RESULTADO.md)
