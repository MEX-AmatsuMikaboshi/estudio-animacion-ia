# Escalera de tijera

**Bodega** · Astra (GPT-6.3, por Codex), encargo 40 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_astra_bodega/escalera/) · Sale de `prueba_astra_bodega/escalera.py`, función `escalera.modelo()`.

- **Qué es.** La escalera de tijera de la bodega, abierta.
- **Cómo está armado.** Dos largueros de subida con peldaños de sección doblada entre ellos; patas de atrás con su cruz de refuerzo; cuatro zapatos que se ensanchan abajo; remaches, un tirante con codo de cada lado y la bisagra de arriba con su charola.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 53.6 cm de ancho × 1.44 m de alto × 87.9 cm de fondo. Altura de 1400 mm (constante `H` de `escalera.py`).
- **Qué lo hace reconocible.** Las dos patas abiertas en A con los peldaños de un lado y la cruz del otro.
- **Huella de uso y su causa.** Un golpe en el peldaño de abajo y huellas de pintura en la charola.
- **Qué le falta según la revisión.** El director no anotó pendientes de la escalera. Astra dudó porque, desde la entrada del cuarto, la charola queda casi de canto.
- **Lo que se ve al girarlo.** Completa en los 16 dibujos; de lado (90° y 270°) se ve la A abierta con los tirantes, que es su mejor perfil.
- **Fuentes que ya citaba su cuarto.** Escalera tipo tijera Truper (Ferremax) y familia de alturas (El Ferretero). Ver `prueba_astra_bodega/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 3.89 % en promedio entre cuadros seguidos (máximo 15.62 %, cuadro 55). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py escalera
```
