# Mueble con televisión

**Sala** · Claude (Opus 5.5, por CLI), encargos 35 y 36 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_claude_casa/sala/muebles/mueble_tv/) · Sale de `prueba_claude_casa/mueble_tv.py`, función `mueble_tv.mueble_tv(3)`.

- **Qué es.** El mueble bajo de la sala con la tele encima, frente al sofá.
- **Cómo está armado.** Mueble de madera de unos 1.40 m con dos puertas abajo, hueco abierto al centro con repisa y el decodificador, cubierta y zoclo metido. Tele plana sobre dos patitas, de marco delgado, con su grosor visible de lado. Portarretratos recargado y los cables que bajan juntos por detrás.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 1.42 m de ancho × 1.17 m de alto × 53.9 cm de fondo.
- **Qué lo hace reconocible.** La pantalla con un solo reflejo en diagonal sobre un mueble bajo de dos puertas.
- **Huella de uso y su causa.** Los cables bajan juntos por detrás hasta el contacto (hay que conectarla); en el portarretratos, una foto de familia (dos siluetas y el mar, sin caras).
- **Qué le falta según la revisión.** Director (35): en `sala_2` la cámara estaba muy abierta y la tele se estiraba; se corrigió en el 36 alejando la cámara. No quedan pendientes anotados del mueble.
- **Lo que se ve al girarlo.** Completo en los 16 dibujos. Por detrás se ve la tapa de la tele y el cable que baja hasta el piso; de canto (90° y 270°) la tele es una línea delgada, como en la realidad.
- **Fuentes que ya citaba su cuarto.** Ghibli G0454, *Recuerdos del ayer* (omoide004), solo observada: tele sobre mueble bajo; Spiral Atlas, sala (CC BY 3.0). Ver `prueba_claude_sala/CRITERIO.md` y `prueba_claude_casa/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 3.11 % en promedio entre cuadros seguidos (máximo 10.13 %, cuadro 54). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py mueble_tv
```
