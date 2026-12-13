# Lavadero de concreto

**Lavandería** · Astra (GPT-6.3, por Codex), encargo 39 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_astra_lavanderia/lavadero/) · Sale de `prueba_astra_lavanderia/lavadero.py`, función `lavadero.modelo()`.

- **Qué es.** El lavadero de concreto de la lavandería, con pileta y tallador.
- **Cómo está armado.** Una sola pieza gruesa sobre dos muretes. Pileta profunda a un lado y tallador inclinado al otro, con lomos redondeados y un canal libre; el separador también muestra su espesor. Llave de pared sobre la pileta y dos salidas que se juntan abajo y van al muro. Un jabón con el vientre gastado.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 1.00 m de ancho × 1.21 m de alto × 70.4 cm de fondo.
- **Qué lo hace reconocible.** Los lomos del tallador junto a la pileta honda, sobre sus dos muretes.
- **Huella de uso y su causa.** El canto grueso tiene dos mellas donde se arrastra la ropa; el jabón está gastado.
- **Qué le falta según la revisión.** Director (39): en `lavanderia_1` el tallador queda tapado y la pieza parece una tina; en `lavanderia_2` sí se entiende.
- **Lo que se ve al girarlo.** Se sostiene en los 16 dibujos. A 12° el tallador casi no se ve y parece tina, igual que en la revisión; a 38° se lee bien. La llave de pared flota sobre la pileta porque su muro no es parte del objeto.
- **Fuentes que ya citaba su cuarto.** Lavaderos de La Libertad, MN del Golfo y Casa Cortés (Materiales Cortés, variante para cobijas de 100 × 70 cm). Ver `prueba_astra_lavanderia/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 1.86 % en promedio entre cuadros seguidos (máximo 5.49 %, cuadro 55). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py lavadero
```
