# Mesa de comedor con mantel

**Comedor** · Astra (GPT-6.3, por Codex), encargo 41 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_astra_comedor/mesa/) · Sale de `prueba_astra_comedor/mesa.py`, función `mesa.modelo()`.

- **Qué es.** La mesa del comedor de la casa, con su mantel. Es la de Astra del encargo 41; la de Claude va aparte.
- **Cómo está armado.** Tablero largo de esquinas suaves, fajas y cuatro patas de madera torneadas que se afinan al bajar. Encima, un paño rectangular corrido unos centímetros que voltea sobre el canto; en cada esquina se juntan los dos vuelos con el cuadrante de tela que queda entre ellos. La cenefa sigue la tela y se dobla con ella.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 1.81 m de ancho × 76.2 cm de alto × 1.09 m de fondo. En el código el tablero mide 2 × 798 por 2 × 448 mm y 762 mm de alto (constantes `A`, `B` y `H` de `mesa.py`). El mantel es un paño de 204 × 132 cm, comprobado orilla por orilla contra el paño plano, con menos de 0.32 mm de diferencia [CÁLCULO de su cuarto].
- **Qué lo hace reconocible.** La caída del mantel, sobre todo la punta de cada esquina, y las patas torneadas que asoman abajo.
- **Huella de uso y su causa.** Acaban de levantarse: el mantel quedó corrido hacia un lado y tiene un tirón cerca de donde se pararon; el centro está en calma.
- **Qué le falta según la revisión.** Director (41): las arrugas cortas del mantel están repartidas casi parejas y no salen de ningún lado. Resolvió lo que había fallado en la cocina de Claude (encargo 36).
- **Lo que se ve al girarlo.** Se sostiene en los 16 dibujos. Desde arriba (38°) la vuelta del mantel sobre el canto se ve como una línea recta que cruza la tela: se entiende, pero se puede confundir con un doblez.
- **Fuentes que ya citaba su cuarto.** Spiral Atlas, comedor y cocina (CC BY 3.0); Ghibli *Arrietty* 019 (karigurashi019), solo observada; fichas de mantel de algodón (Bulk Pantry), lino con vainica (Ulster Linen, p. 11) y franjas (All Cotton and Linen). Ver `prueba_astra_comedor/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 2.43 % en promedio entre cuadros seguidos (máximo 7.26 %, cuadro 51). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py mesa_comedor_astra
```
