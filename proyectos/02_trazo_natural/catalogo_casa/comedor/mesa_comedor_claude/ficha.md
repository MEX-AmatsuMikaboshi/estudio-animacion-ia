# Mesa de comedor de patas torneadas

**Comedor** · Claude (Opus 5.5, por CLI), encargo 34 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_claude_objetos/mesa/) · Sale de `prueba_claude_objetos/modelos.py`, función `modelos.mesa(2)`.

- **Qué es.** Mesa de comedor para seis, de patas torneadas. Es la de Claude del encargo 34; en el comedor de Astra va la otra. Hecha con el motor propio de Claude de ese encargo (`motor.py`), no con la pluma de Astra: su línea es distinta a la del resto del catálogo.
- **Cómo está armado.** Tablero de cuatro tablas con 60 mm de vuelo, faldón de 100 mm con moldura abajo, y patas con un bloque cuadrado arriba (donde entra el faldón) y torneado abajo: jarrón, anillos y pie de bola.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 1.50 m de ancho × 88.0 cm de alto × 85.0 cm de fondo. El encargo 34 eligió 150 × 85 × 76 cm [DECISIÓN DE DISEÑO dentro del rango de Castlery]; la caja de arriba cuenta lo que hay encima.
- **Qué lo hace reconocible.** El paso del bloque cuadrado al torneado de las patas, la moldura del faldón y las juntas del tablero.
- **Huella de uso y su causa.** Alguien acaba de comer: servilletero al centro, salero y pimentero, un tortillero con tapa y un mantelito chueco con plato y cuchara. La esquina del frente izquierda está gastada.
- **Qué le falta según la revisión.** Claude (34): el perfil torneado lo inventó él, sin una pata real medida, y no tiene sillas. El director juzgó el encargo 34 por debajo de Astra: la línea se decide punto por punto y en los contactos parpadea.
- **Lo que se ve al girarlo.** Completa en los 16 dibujos. Las cosas de encima se ven chicas y se pierden a 12°. Su línea es más pareja y más gruesa en el contorno que la de la pluma de Astra.
- **Fuentes que ya citaba su cuarto.** Spiral Atlas, `dining.jpg` (CC BY 3.0): patas torneadas y faldón con moldura; medidas de Castlery (resumen del buscador) [SIN VERIFICAR en la página]. Ver `prueba_claude_objetos/CRITERIO.md` y `RESULTADO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 2.5 % en promedio entre cuadros seguidos (máximo 6.92 %, cuadro 16). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py mesa_comedor_claude
```
