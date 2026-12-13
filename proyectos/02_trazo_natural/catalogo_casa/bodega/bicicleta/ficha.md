# Bicicleta urbana

**Bodega** · Astra (GPT-6.3, por Codex), encargo 40 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_astra_bodega/bicicleta/) · Sale de `prueba_astra_bodega/bicicleta.py`, función `bicicleta.modelo()`.

- **Qué es.** La bicicleta urbana de una velocidad de la bodega, recargada en el muro. El mejor objeto de la casa hasta ahora, según el director.
- **Cómo está armado.** Cuadro de acero de triángulo abierto, sillín gastado sobre sus rieles, tija y abrazadera, horquilla curva, dos pares de tirantes, dos ruedas con cámara, rin, válvula y rayos cruzados; manubrio girado con su freno; dos cables de las manetas a los frenos de pinza; cadena sobre el plato calado y los pedales opuestos.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 1.72 m de ancho × 1.06 m de alto × 62.3 cm de fondo. Ruedas de 344 mm de radio (constante `R` de `bicicleta.py`). La cadena cierra con 100 eslabones de 12.7 mm en un plano y el manubrio va girado 12° [CÁLCULO de su cuarto].
- **Qué lo hace reconocible.** El cuadro con sus dos ruedas de rayos y la cadena: se lee bici desde cualquier lado.
- **Huella de uso y su causa.** El sillín está gastado y se ven el roce del talón y del puño contra la pared. En el cuadro hay raspones.
- **Qué le falta según la revisión.** Director (40): los raspones del cuadro, vistos de cerca, parecen garabatos.
- **Lo que se ve al girarlo.** Completa en los 16 dibujos: el manubrio, la horquilla y la rueda giran juntos y las dos llantas tocan el piso. De frente y por atrás (90° y 270°) los rayos y cables se juntan en una mancha de líneas finas.
- **Fuentes que ya citaba su cuarto.** Fichas de transmisión y frenos (Jitensha), perfil y asiento (99 Spokes, State Bicycle 4130) y paso de cadena (Sheldon Brown); Ghibli *Recuerdos del ayer* (omoide003), *Susurros del corazón* (mimi015) y *La colina de las amapolas* (kokurikozaka019), solo observadas. Ver `prueba_astra_bodega/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 3.58 % en promedio entre cuadros seguidos (máximo 10.7 %, cuadro 52). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py bicicleta
```
