# Librero chico

**Cuarto del hijo** · Claude (Opus 5.5, por CLI), encargo 38 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_claude_cuarto/cuarto/repisa/) · Sale de `prueba_claude_cuarto/repisa.py`, función `repisa.repisa(3)`.

- **Qué es.** El librero chico del hijo, bajo la ventana de su cuarto. En el código se llama `repisa`.
- **Cómo está armado.** Dos costados atornillados (se ven las cabezas de los tornillos), cubierta, tres entrepaños, zoclo y respaldo. Adentro, libros de alturas distintas, unos acostados y otros recargados, y una cajita de colores; encima, un bote con lápices.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 73.6 cm de ancho × 1.07 m de alto × 31.4 cm de fondo.
- **Qué lo hace reconocible.** Los entrepaños con libros desordenados y el bote de lápices arriba.
- **Huella de uso y su causa.** Los libros no están formados: unos se cayeron de lado y otros se recargan en el vecino, como los deja un niño que saca uno y no lo regresa.
- **Qué le falta según la revisión.** El director no anotó pendientes del librero. En `cuarto_1` queda cortado en la orilla con una mancha que no se entiende, pero eso es de la cámara del cuarto.
- **Lo que se ve al girarlo.** Completo en los 16 dibujos. La espalda es un tablero liso y los costados llevan un nudo cada uno, en distinto lugar.
- **Fuentes que ya citaba su cuarto.** Spiral Atlas, "single bedroom" (CC BY 3.0), por el librero de cubos bajo la ventana; su armado es [DECISIÓN DE DISEÑO]. Ver `prueba_claude_cuarto/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 4.3 % en promedio entre cuadros seguidos (máximo 21.07 %, cuadro 16). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py librero
```
