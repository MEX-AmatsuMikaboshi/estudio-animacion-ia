# Mochila

**Cuarto del hijo** · Claude (Opus 5.5, por CLI), encargos 38 y 45 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_claude_cuarto/cuarto/mochila/) · Sale de `prueba_claude_correcciones/mochila_c.py`, función `mochila_c.mochila(3)`.

- **Qué es.** La mochila de la escuela del hijo. En su cuarto está en el piso, recargada en la pata del escritorio.
- **Cómo está armado.** Cuerpo de lona con fondo reforzado, bolsa de enfrente con cierre, bolsa de costado, dos cierres con jaladores, asa cosida a la tapa, tirantes acolchados que se tuercen al bajar y una etiqueta sin letras. Un cuaderno de dos pastas se asoma por la boca abierta.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 35.1 cm de ancho × 42.6 cm de alto × 21.7 cm de fondo. Toma la escala de la mochila del catálogo viejo: Bokhari B1201, 35 × 12 × 40 cm (ficha del fabricante). Su punto más bajo queda a 6.6 mm del piso del modelo.
- **Qué lo hace reconocible.** La bolsa de enfrente con su cierre, los dos tirantes del lado de la espalda y el asa arriba.
- **Huella de uso y su causa.** Va medio vacía, así que se hunde arriba; el cierre quedó abierto y el cuaderno se asoma.
- **Qué le falta según la revisión.** Los pliegues que hacían una carita ya se corrigieron (encargo 45). Director (45): de lado y por atrás (255°), el cuaderno, el asa y la boca se juntan en picos y cuesta leerlos.
- **Lo que se ve al girarlo.** Se reconoce en los 16 dibujos. Los pliegues nacen de la esquina del cuaderno. De lado, los tirantes se juntan con el cuerpo y ahí brinca un poco la línea.
- **Fuentes que ya citaba su cuarto.** Bokhari B1201, ficha del fabricante (https://bokhari.no/wp-content/uploads/B1201-Backpack.pdf#page=1), por la escala; la mochila del catálogo viejo (`catalogo_objetos/mochila_lona`) para la comparación. Ver `prueba_claude_cuarto/RESULTADO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 2.15 % en promedio entre cuadros seguidos (máximo 13.77 %, cuadro 51). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py mochila
```
