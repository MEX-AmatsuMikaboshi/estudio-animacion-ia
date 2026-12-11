# T61 · El libro, el cojín y la alfombra

En el primer plano el libro cae desde 245 mm y hunde el centro de un asiento. El borde del cojín conserva su curva y se marcan pliegues cortos al lado del libro. En el segundo plano una pata empuja la alfombra. El pliegue cede un poco cuando para la mesa y queda levantado.

[Video en línea v2](sala_interacciones.mp4) · [Tira de ocho dibujos](tira.png) · [Medidas](medidas.json) · [Plano de la sala](../../nivel_9_fondos/sala/sala.png).

| Prueba | Estado | Resultado |
|---|---|---|
| Libro y cojín | APROBADA | [MEDIDO] Golpe a 0,973 s. Hundimiento máximo de 66 mm y final de 48 mm. Error de apoyo inferior a 0,001 mm. |
| Mesa, alfombra y piso | APROBADA | [MEDIDO] La mesa avanza 412 mm. La cresta de la alfombra mide 108,70 mm en su punto más alto y termina en 87,17 mm sobre la tela plana. |
| Penetración en los contactos | APROBADA | [MEDIDO] 0 instantes con penetración en 1 294 evaluaciones de las superficies dibujadas. |
| Video y visibilidad | APROBADA | [MEDIDO] 130 cuadros a 24 fps, agrupados en 65 dibujos, en 1 920 × 1 080 y gris neutro. Los dos métodos de visibilidad coincidieron en 16 380 168 muestras. |
| Naturalidad comparada con trazos humanos de la misma acción | NO EJECUTADA | Revisión visual de la puesta en escena, sin cotejo de trazos. |

[DECISIÓN DE DISEÑO] Se eligieron el hundimiento, la amplitud del pliegue y el ritmo de recuperación para que se aprecien en línea. La deformación se anima con poses de espuma y tela. Los apoyos se comprueban sobre los triángulos que se dibujan.

```powershell
python -I -B proyectos/02_trazo_natural/nivel_13_interacciones/sala/generar.py
```
