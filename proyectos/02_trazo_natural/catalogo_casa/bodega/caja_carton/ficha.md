# Caja de cartón

**Bodega** · Astra (GPT-6.3, por Codex), encargo 40 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_astra_bodega/carton/) · Sale de `prueba_astra_bodega/carton.py`, función `carton.modelo()`.

- **Qué es.** Una caja de cartón de la bodega, de las que van en el anaquel.
- **Cómo está armado.** Cuerpo y tapas construidos sobre el mismo borde blando; solapas de arriba que no cierran del todo; una cinta que sale de una cara y vuelve por otra. Los canales del cartón solo se ven en una rotura.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 39.4 cm de ancho × 24.8 cm de alto × 30.7 cm de fondo. Caja de 380 × 235 × 288 mm (argumentos de `carton.caja` en `modelo()`).
- **Qué lo hace reconocible.** Las solapas de arriba con la cinta que las cruza y baja por el frente.
- **Huella de uso y su causa.** Una esquina hincada por el peso de lo que llevaba encima y la boca combada.
- **Qué le falta según la revisión.** Director (40): en el anaquel, las seis cajas tienen la cinta casi en el mismo lugar.
- **Lo que se ve al girarlo.** Se sostiene en los 16 dibujos; la esquina hincada se lee como golpe desde los dos lados.
- **Fuentes que ya citaba su cuarto.** Cartón corrugado (Fibre Box Association) y cajas de una mudanza (North Country Public Radio). Ver `prueba_astra_bodega/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 2.46 % en promedio entre cuadros seguidos (máximo 7.39 %, cuadro 56). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py caja_carton
```
