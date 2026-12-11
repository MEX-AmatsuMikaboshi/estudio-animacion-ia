# Lavabo ovalado empotrado con grifo y desagüe

- **Medidas de referencia.** Kohler publica 432 × 356 mm para la boca del Caxton K-2210-G, con 112 mm de profundidad y un orificio de 44 mm. El grifo Kohler K-13474 tiene 308 mm de alto, un alcance de 157 mm, la salida a 229 mm de la cubierta, un cuerpo de 76 mm de ancho y un diámetro de base de 67 mm. Se tomaron como referencias de dibujo de dos piezas independientes. [Taza Caxton, páginas 2 y 3](https://techcomm.kohler.com/techcomm/pdf/K-2210-G_spec_US-CA_Kohler_en.pdf#page=2) · [Grifo de cuello de cisne, página 3](https://techcomm.kohler.com/techcomm/pdf/K-13474_spec_US-CA_Kohler_en.pdf#page=3).
- **[DECISIÓN DE DISEÑO]** El dibujo usa una cubierta de 620 × 535 × 26 mm, con el eje del grifo a 42 mm del borde posterior de la taza. Esas medidas y el perfil intermedio de la curva del caño quedan [SIN VERIFICAR] [DATO NO VERIFICADO] como especificaciones de los productos de referencia.
- **Construcción.** Abrir un hueco oval en la cubierta. Colgar la taza bajo ese borde y dejar un orificio real en su fondo. Centrar el grifo detrás de la taza y orientar su salida hacia el interior. Se dibujan las piezas visibles de un lavabo seco.

La hoja reúne ocho ángulos a cada altura de −26°, 12° y 61°. El video dibuja primero el lavabo trazo a trazo y después da una vuelta completa a 12° y otra a 61°. [Examen](RESULTADO.md) · [Datos por vista](examen.json).

Desde la raíz del estudio:

```powershell
python -B -I proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/lavabo/guion.json
```
