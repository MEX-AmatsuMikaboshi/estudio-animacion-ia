# Alacena

**Cocina** · Claude (Opus 5.5, por CLI), encargos 36 y 38 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_claude_cuarto/cocina/alacena/) · Sale de `prueba_claude_cuarto/tarja.py`, función `tarja.alacena(3)`.

- **Qué es.** La alacena de dos puertas que cuelga sobre el mueble de la tarja, en la cocina.
- **Cómo está armado.** Caja de madera colgada, con repisa adentro y dos puertas de marco y tablero con veta, cada una con su jaladera. Adentro, frascos, tazas y un plato.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 1.00 m de ancho × 64.0 cm de alto × 66.4 cm de fondo. En el cuarto cuelga a unos 60 cm sobre la cubierta [SIN VERIFICAR, medida común según su cuarto].
- **Qué lo hace reconocible.** Las dos puertas de tablero; la abierta deja ver la repisa con los frascos.
- **Huella de uso y su causa.** Una puerta quedó abierta: alguien sacó algo y no la cerró.
- **Qué le falta según la revisión.** Director (38): las vetas de las puertas son rayitas casi iguales en el mismo lugar de cada tablero. Claude anotó que la puerta abierta solo se nota desde la cámara 1.
- **Lo que se ve al girarlo.** Completa en los 16 dibujos. Está hecha para verse colgada y desde abajo; aquí solo se mira desde arriba, así que se ve su tapa de arriba, que en la cocina nunca se ve. Por detrás es un tablero liso y asoma la orilla de la puerta abierta.
- **Fuentes que ya citaba su cuarto.** Altura sobre la cubierta [SIN VERIFICAR]; el armado de puertas de tablero sigue la carpintería de la recámara de Astra. Ver `prueba_claude_casa/CRITERIO.md` y `prueba_claude_cuarto/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 3.03 % en promedio entre cuadros seguidos (máximo 27.05 %, cuadro 17). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py alacena
```
