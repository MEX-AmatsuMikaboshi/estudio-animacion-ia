# Taza con plato y cucharita

**Comedor** · Astra (GPT-6.3, por Codex), con arreglos de Claude, encargos 41 y 45 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_astra_comedor/servicio/) · Sale de `prueba_claude_correcciones/servicio_c.py`, función `servicio_c.modelo()`.

- **Qué es.** Una taza con su plato y su cucharita, dejada en la mesa del comedor al levantarse.
- **Cómo está armado.** Plato con su anillo de apoyo y su ala; taza de loza con pie, una banda a media altura, labio y asa; la cucharita recargada dentro de la taza, con el mango hacia afuera.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 17.2 cm de ancho × 15.1 cm de alto × 17.2 cm de fondo.
- **Qué lo hace reconocible.** La taza sobre su plato con la cuchara asomando: se lee "café después de comer".
- **Huella de uso y su causa.** Servicio a medio recoger: la cucharita quedó adentro y hay un puntito dentro de la taza, en el mismo lugar desde todos los ángulos (parece una gota).
- **Qué le falta según la revisión.** El director no anotó pendientes de la taza.
- **Lo que se ve al girarlo.** Se sostiene en los 16 dibujos; el asa se esconde detrás de la taza cuando debe. El pedacito suelto a 270° era la punta del asa y ya se quitó (encargo 45).
- **Fuentes que ya citaba su cuarto.** Su cuarto no cita fuente propia para la taza; la loza del comedor se apoyó en el catálogo Ánfora (2021, p. 34). Ver `prueba_astra_comedor/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 0.63 % en promedio entre cuadros seguidos (máximo 1.93 %, cuadro 44). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py servicio
```
