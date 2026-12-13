# Escritorio con la tarea

**Cuarto del hijo** · Claude (Opus 5.5, por CLI), encargo 38 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_claude_cuarto/cuarto/escritorio/) · Sale de `prueba_claude_cuarto/escritorio.py`, función `escritorio.escritorio(3)`.

- **Qué es.** El escritorio del hijo, contra la pared derecha de su cuarto, con la tarea de anoche encima.
- **Cómo está armado.** Cubierta de tabla, faldón, un cajón con jaladera de botón, cuatro patas que se afinan y un travesaño atrás, abajo. Encima: cuaderno abierto (el mismo modelo que el de la sala), libro de texto, lápiz, goma, sacapuntas con virutas, estuche abierto y una lámpara de brazo.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 1.00 m de ancho × 1.08 m de alto × 55.0 cm de fondo. Escritorio de 72 cm de alto [SIN VERIFICAR, medida de uso común según su cuarto].
- **Qué lo hace reconocible.** La lámpara de brazo inclinada sobre la tarea y el cuaderno abierto con la página a medio escribir.
- **Huella de uso y su causa.** La tarea quedó a medias: el lápiz encima de la página, virutas del sacapuntas sueltas y el estuche abierto.
- **Qué le falta según la revisión.** El director no anotó pendientes del escritorio. En `cuarto_1` la cámara está muy abierta (regla 12), pero eso es del cuarto, no del mueble.
- **Lo que se ve al girarlo.** Completo en los 16 dibujos. Desde atrás y desde arriba (180°, 38°) la lámpara tapa parte del cuaderno, como pasaría de verdad. Las rayas de la página se leen como escritura sin letras.
- **Fuentes que ya citaba su cuarto.** Spiral Atlas, "single bedroom" (CC BY 3.0), para la posición del escritorio contra la pared. Ver `prueba_claude_cuarto/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 2.76 % en promedio entre cuadros seguidos (máximo 12.43 %, cuadro 52). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py escritorio
```
