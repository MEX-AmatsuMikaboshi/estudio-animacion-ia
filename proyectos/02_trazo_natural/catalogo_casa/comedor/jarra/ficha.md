# Jarra de vidrio con agua

**Comedor** · Astra (GPT-6.3, por Codex), encargo 41 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_astra_comedor/jarra/) · Sale de `prueba_astra_comedor/jarra.py`, función `jarra.modelo()`.

- **Qué es.** La jarra de agua de la sobremesa, sobre la mesa del comedor.
- **Cómo está armado.** Vidrio de panza amplia, boca con pico, asa con sus dos uniones, fondo grueso y agua a media altura. Todo es línea: el vidrio se lee por su borde, su fondo y la superficie del agua.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 23.6 cm de ancho × 23.8 cm de alto × 17.4 cm de fondo. El nivel del agua está a 104 mm (constante `NIVEL` de `jarra.py`).
- **Qué lo hace reconocible.** La panza con el pico y el asa, y la elipse del agua que se ve a través del vidrio.
- **Huella de uso y su causa.** Ya se sirvió: el agua quedó a media altura.
- **Qué le falta según la revisión.** Astra dudó de que en la toma alta haya poco fondo para verse desviado a través del agua. El director la puso entre lo que funciona: se lee como vidrio.
- **Lo que se ve al girarlo.** Se sostiene en los 16 dibujos. Desde atrás el asa se ve a través del vidrio, como debe. De canto (90° y 270°) el asa queda como una barra en medio de la jarra; se entiende, pero se lee menos.
- **Fuentes que ya citaba su cuarto.** Catálogo Libbey 2024 (p. 18) y jarra de vidrio soplado de Abarrot. Ver `prueba_astra_comedor/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 1.0 % en promedio entre cuadros seguidos (máximo 2.81 %, cuadro 46). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py jarra
```
