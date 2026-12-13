# Regadera con cortina

**Baño** · Astra (GPT-6.3, por Codex), con arreglos de Claude, encargos 37 y 45 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_astra_bano/regadera/) · Sale de `prueba_claude_correcciones/regadera_c.py`, función `regadera_c.regadera()`.

- **Qué es.** La regadera del baño: el rincón de azulejo con su plato, la salida, las llaves y la cortina recogida.
- **Cómo está armado.** Dos muros de 10 cm en escuadra, con azulejo por dentro; plato con borde bajo y coladera; brazo curvo que nace de un chapetón y cabeza orientada al centro; dos llaves; una repisa con botellas; tubo en escuadra con la cortina de argollas recogida a un lado.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 1.21 m de ancho × 2.30 m de alto × 1.22 m de fondo.
- **Qué lo hace reconocible.** La salida de agua con su brazo sobre las dos llaves y la cortina de argollas.
- **Huella de uso y su causa.** La cortina se corrió para salir: las argollas están juntas a la derecha y más abiertas hacia la última, que se arrastró.
- **Qué le falta según la revisión.** Director (37): los dobleces de la cortina son casi iguales y la orilla de abajo hace la misma onda cinco veces (regla 11); en `bano_1` el tubo de la cortina corre pegado a la moldura del azulejo (regla 16); algunas juntas sueltas del azulejo parecen rayas perdidas.
- **Lo que se ve al girarlo.** Se entiende desde adentro del baño. Desde atrás (90° a 180°) solo se ven los muros, que por fuera ya son lisos (encargo 45).
- **Fuentes que ya citaba su cuarto.** Regadera Azyco 807CSCC y conjunto Lotta Cruz (Stretto); cortina IKEA Stavbjörnbär y bandas de Plus Nao; cenefa de talavera de My Rustica. Ver `prueba_astra_bano/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 4.83 % en promedio entre cuadros seguidos (máximo 18.16 %, cuadro 7). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py regadera
```
