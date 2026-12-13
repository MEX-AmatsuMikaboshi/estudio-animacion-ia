# Lavadora de carga frontal

**Lavandería** · Astra (GPT-6.3, por Codex), encargo 39 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_astra_lavanderia/lavadora/) · Sale de `prueba_astra_lavanderia/lavadora.py`, función `lavadora.modelo()`.

- **Qué es.** La lavadora de carga frontal de la lavandería, debajo del tendedero.
- **Cómo está armado.** Patas, zócalo, cuerpo de lámina con dobleces y paneles en relieve a los lados, tapa, panel de mandos, ojo de vidrio encajado en su empaque con parte del tambor y una hendidura para la mano. Por detrás, mangueras de entrada y desagüe conectadas a la llave de pared.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 60.0 cm de ancho × 1.08 m de alto × 76.6 cm de fondo. Conserva las medidas generales del guion de la lavadora del catálogo viejo (`catalogo_objetos/lavadora_frontal/guion.json`).
- **Qué lo hace reconocible.** La puerta redonda de vidrio en el frente y el panel de mandos arriba.
- **Huella de uso y su causa.** Se conservó la carga frontal para poder doblar ropa encima sin levantar una tapa bajo el tendedero; las mangueras llegan a la llave por detrás.
- **Qué le falta según la revisión.** El director no anotó pendientes de la lavadora.
- **Lo que se ve al girarlo.** Completa en los 16 dibujos. La llave de la pared va con la lavadora, así que flota detrás de ella sin muro; las mangueras sí se entienden.
- **Fuentes que ya citaba su cuarto.** Ficha de la LG WM12WVC4S6 (México) y vistas de puerta y selector (Claro Shop). Ver `prueba_astra_lavanderia/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 2.95 % en promedio entre cuadros seguidos (máximo 14.42 %, cuadro 70). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py lavadora
```
