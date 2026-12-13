# Plancha en su burro

**Lavandería** · Astra (GPT-6.3, por Codex), con arreglos de Claude, encargos 44 y 45 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_astra_cocina/plancha/) · Sale de `prueba_claude_correcciones/plancha_c.py`, función `plancha_c.modelo()`.

- **Qué es.** Plancha parada en su burro, con una playera a medio planchar. Va en la lavandería.
- **Cómo está armado.** Tabla acolchada de punta curva, dos patas cruzadas con su perno, travesaños con tapones, plancha con suela de vapor, asa hueca y cable que cae hasta el piso.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 1.38 m de ancho × 1.12 m de alto × 45.0 cm de fondo.
- **Qué lo hace reconocible.** Las patas en X, la tabla en punta y la plancha parada.
- **Huella de uso y su causa.** La playera está lisa donde ya pasó la plancha y arrugada donde cuelga.
- **Qué le falta según la revisión.** El cuello y las mangas de la playera se corrigieron en el encargo 45. El director no anotó más pendientes.
- **Lo que se ve al girarlo.** Completa en los 16 dibujos. A 90° y 270° las patas se enciman y se confunden.
- **Fuentes que ya citaba su cuarto.** Burros de Corby, Joseph Joseph y Alkosto. Ver `prueba_astra_cocina/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 1.98 % en promedio entre cuadros seguidos (máximo 8.04 %, cuadro 57). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py plancha_burro
```
