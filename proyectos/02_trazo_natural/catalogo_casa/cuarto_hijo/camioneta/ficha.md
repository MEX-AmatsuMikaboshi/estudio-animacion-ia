# Camioneta de juguete

**Cuarto del hijo** · Claude (Opus 5.5, por CLI), encargo 38 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_claude_cuarto/cuarto/camioneta/) · Sale de `prueba_claude_cuarto/juguetes.py`, función `juguetes.camioneta(3)`.

- **Qué es.** La camioneta de juguete del hijo, de lámina con ruedas. En su cuarto está en el piso junto a la cama, donde jugaba antes de dormir.
- **Cómo está armado.** Chasis, cabina con ventanas, cofre con dos faros, defensa delantera, caja de carga abierta con sus tres paredes y cuatro ruedas con rin.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 18.8 cm de ancho × 10.2 cm de alto × 10.8 cm de fondo.
- **Qué lo hace reconocible.** La cabina alta entre el cofre corto y la caja abierta: se lee pickup a la primera.
- **Huella de uso y su causa.** Ninguna en el juguete mismo; su historia es dónde quedó en el piso.
- **Qué le falta según la revisión.** El director no anotó pendientes. Visto aquí: todo es de cantos redondos parejos y nuevo; un juguete de lámina usado tendría algún golpe o la pintura gastada en las orillas.
- **Lo que se ve al girarlo.** Completa en los 16 dibujos. En el código el frente no mira a −Z: el cofre se ve a 270° y a 0° se ve el costado.
- **Fuentes que ya citaba su cuarto.** Su cuarto no cita una fuente propia; el armado es [DECISIÓN DE DISEÑO] de Claude. Ver `prueba_claude_cuarto/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 1.81 % en promedio entre cuadros seguidos (máximo 6.75 %, cuadro 16). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py camioneta
```
