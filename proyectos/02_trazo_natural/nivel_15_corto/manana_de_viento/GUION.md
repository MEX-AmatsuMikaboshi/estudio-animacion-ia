# Mañana de viento en el parque · Guion gráfico

Una ráfaga desprende una hoja del árbol. La hoja cruza el parque mientras el columpio se mece y un balón rueda hasta el pie de la banca. Cuando el viento cede, la hoja queda junto a la margarita.

[Guion gráfico](guion_grafico.png) · [Encuadres y tiempos](planos.json)

| Tiempo | Plano | Acción y corte |
|---|---|---|
| 0–3,50 s | 1. El parque | El árbol y el columpio están en reposo. La copa se inclina hacia la derecha. Cortar cuando la hoja se separa. |
| 3,50–6,50 s | 2. La hoja | Acercarse al lado derecho de la copa. La hoja sale hacia la derecha sin invertir su dirección en el corte. |
| 6,50–10,50 s | 3. El columpio | La hoja cruza por delante. Debajo, el asiento vacío empieza a mecerse. Dejar que el asiento regrese una vez antes de cambiar de foco. |
| 10,50–14 s | 4. La banca | El balón entra rodando y se detiene contra una pata. Dejar una pausa breve después del toque. |
| 14–18,50 s | 5. La margarita | La hoja baja hacia la raíz. El tallo cede hacia la derecha y recupera la vertical con un vaivén corto. |
| 18,50–22,50 s | 6. El parque en calma | Volver al encuadre inicial con el balón junto a la banca y la hoja en el piso. El último plano sostiene el reposo. |

[DECISIÓN DE DISEÑO] El arco emocional va de la quietud a la sorpresa y de vuelta a la calma. Cada corte sigue una consecuencia de la misma ráfaga. El primer corte cae en medio del despegue, el del balón deja respirar el golpe y el cierre se queda en quietud. La mirada viaja con la hoja, baja del columpio al balón y encuentra la flor junto al suelo. Las cámaras se quedan del mismo lado del parque y el viento avanza hacia la derecha en pantalla. Los objetos conservan su posición en el espacio y el tiempo sigue de un plano al otro. Con estos criterios se recorren las seis prioridades de edición de Walter Murch. [Murch, segunda edición, p. 18, ficha editorial](https://www.silmanjamespress.com/shop/filmmaking-directing/in-the-blink-of-an-eye2nd-edition/) · [Murch explica su aplicación](https://www.youtube.com/watch?v=9-6-7bCBlLU).

[DECISIÓN DE DISEÑO] La margarita se adelantó al borde del camino para que la banca no tapara los pétalos ni el lugar donde aterriza la hoja. La línea del tallo y los pétalos vuelve al reposo durante el quinto plano.

## Regeneración

Desde la raíz del estudio. El comando guarda el guion gráfico con dibujos de la escena, en línea v2 y en gris neutro.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_15_corto/manana_de_viento/generar.py --guion
```
