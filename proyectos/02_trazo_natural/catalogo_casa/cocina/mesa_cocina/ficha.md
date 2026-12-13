# Mesa chica con mantel

**Cocina** · Claude (Opus 5.5, por CLI), encargos 36 y 38 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_claude_cuarto/cocina/mesa_cocina/) · Sale de `prueba_claude_cuarto/mesa_cocina.py`, función `mesa_cocina.mesa_cocina(3)`.

- **Qué es.** La mesa chica de la cocina, con mantel de tela, donde se come de diario. A su lado van dos sillas de listones de Astra.
- **Cómo está armado.** Cubierta sobre cuatro patas rectas que se afinan. El mantel de algodón se calcula desde el paño extendido: arriba plano, da una vuelta redonda en el canto y luego cae; en cada esquina el sobrante cuelga en punta con pliegues en abanico. Encima, un chiquihuite con su servilleta y el salero con su pimentero.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 91.1 cm de ancho × 85.7 cm de alto × 72.5 cm de fondo.
- **Qué lo hace reconocible.** El chiquihuite tapado con la servilleta, cuyas puntas cuelgan por fuera, y el mantel con sus puntas en las esquinas.
- **Huella de uso y su causa.** Se están calentando tortillas: el chiquihuite espera en la mesa con la servilleta encima.
- **Qué le falta según la revisión.** Director (38): los pliegues del mantel son rayitas sueltas y parejas que no nacen de las ondas de la orilla; en `cocina_2` el lado izquierdo se enreda.
- **Lo que se ve al girarlo.** Se sostiene en los 16 dibujos. Desde arriba, la punta del mantel baja pegada a la pata como una espina, y las patas terminan en punta, como lápiz.
- **Fuentes que ya citaba su cuarto.** Su cuarto no cita una fuente de producto; el cálculo de la tela desde el paño extendido viene de la cama de Astra (`prueba_astra_recamara/`). Ver `prueba_claude_cuarto/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 2.74 % en promedio entre cuadros seguidos (máximo 11.04 %, cuadro 52). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py mesa_cocina
```
