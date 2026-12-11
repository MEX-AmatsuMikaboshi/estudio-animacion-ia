# Mañana de viento en el parque

Una ráfaga suelta una hoja del árbol. La hoja cruza por delante del columpio vacío y el balón rueda hasta tocar una pata de la banca. Cerca del suelo, la margarita se dobla y recupera la vertical. La hoja queda tumbada al lado del tallo. [Ver el corto](manana_de_viento.mp4) · [Abrir el guion gráfico](guion_grafico.png) · [Encuadres, montaje y fuente](GUION.md).

| Plano | Qué mirar | Tira |
|---|---|---|
| Parque antes de la ráfaga | La copa cambia de forma mientras el tronco conserva el apoyo. En el plano general, la hoja es pequeña. | [Parque](tira_01_parque.png) |
| Vuelo de la hoja | El corte acerca la copa y la hoja sale por abajo a la derecha. | [Hoja](tira_02_hoja.png) |
| Columpio vacío | La hoja continúa de izquierda a derecha mientras el asiento oscila debajo. | [Columpio](tira_03_columpio.png) |
| Banca | La hoja sale al comienzo del plano. El balón entra en cuadro y cambia el dibujo de sus paneles antes de parar contra la pata. | [Balón](tira_04_banca.png) |
| Margarita | Se ve el tallo completo. La hoja cambia de orientación y su contorno permanece reconocible al tocar el suelo. | [Margarita](tira_05_margarita.png) |
| Calma | El plano general vuelve a mostrar el lugar y sostiene el reposo. | [Calma](tira_06_calma.png) |

- **Formato y visibilidad · APROBADA.** [MEDIDO] Seis planos y 22,5 s a 1920 × 1080 y 24 fps. Los 540 cuadros son de gris neutro y forman 270 pares idénticos. Las dos comprobaciones del tapado coincidieron en 42 525 930 comparaciones.
- **Dirección y apoyos · APROBADA en el alcance medido.** [MEDIDO] Un mismo desplazamiento de referencia en el sentido del viento se ve hacia la derecha en las seis cámaras. En 1 073 muestras, la hoja nunca bajó del plano del piso. La base de la flor apoya a 0 mm. La separación final entre el balón y la cara plana de la pata es inferior a una millonésima de milímetro.
- **Naturalidad frente a trazos humanos de la misma escena · NO EJECUTADA.** Abrí las seis tiras del archivo montado y volví a ver los dos últimos planos tras el ajuste del aterrizaje. El cierre de cuatro segundos y el movimiento contenido del columpio son [DECISIÓN DE DISEÑO]. La lectura del ritmo y del trazo queda para revisión del usuario. [Datos de la verificación](medidas.json).

## Regeneración

Desde la raíz del estudio, con un plano a la vez en CPU.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_15_corto/manana_de_viento/generar.py
```
