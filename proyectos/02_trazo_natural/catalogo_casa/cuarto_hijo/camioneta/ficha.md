# Camioneta de juguete

**Cuarto del hijo** · Claude (Opus 5.5, por CLI), encargos 38 y 45 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_claude_cuarto/cuarto/camioneta/) · Sale de `prueba_claude_correcciones/juguetes_c.py`, función `juguetes_c.camioneta(3)`.

- **Qué es.** La camioneta de juguete del hijo, de lámina con ruedas. En su cuarto está en el piso junto a la cama, donde jugaba antes de dormir.
- **Cómo está armado.** Chasis con ejes y estribos, cabina con ventanas y puertas con manija, cofre con parrilla y dos faros, defensas, salpicaderas, caja de carga con la orilla enrollada y cuatro ruedas con rin.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 10.8 cm de ancho × 10.2 cm de alto × 19.1 cm de fondo.
- **Qué lo hace reconocible.** La cabina alta entre el cofre corto y la caja abierta: se lee pickup a la primera.
- **Huella de uso y su causa.** Una abolladura y las pestañas dobladas de un juguete de lámina que ya se usó.
- **Qué le falta según la revisión.** Se veía simple y miraba de lado; se corrigió en el encargo 45. El cuarto del hijo todavía tiene la versión anterior.
- **Lo que se ve al girarlo.** Completa en los 16 dibujos, con el frente hacia la cámara de 0°. Desde arriba, dentro de la caja se ven las jorobas de las salpicaderas.
- **Fuentes que ya citaba su cuarto.** Su cuarto no cita una fuente propia; el armado es [DECISIÓN DE DISEÑO] de Claude. Ver `prueba_claude_cuarto/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 2.19 % en promedio entre cuadros seguidos (máximo 8.94 %, cuadro 34). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py camioneta
```
