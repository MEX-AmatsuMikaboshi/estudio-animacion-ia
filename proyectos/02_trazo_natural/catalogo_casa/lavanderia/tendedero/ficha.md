# Tendedero con ropa

**Lavandería** · Astra (GPT-6.3, por Codex), encargo 39 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_astra_lavanderia/tendedero/) · Sale de `prueba_astra_lavanderia/tendedero.py`, función `tendedero.modelo()`.

- **Qué es.** El tendedero de la lavandería: la cuerda de muro a muro con la ropa de la mamá y del hijo. El mejor objeto de ese cuarto, según el director.
- **Cómo está armado.** Argollas en dos muros, cuerda que cambia de pendiente donde carga cada pinza, pinzas de dos mordazas de madera y resorte con inclinaciones distintas. Cuelgan una sábana doblada sobre la cuerda, un pantalón de mezclilla de la pretina, dos calcetines chicos y una camisa de manga corta con bolsa.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 3.56 m de ancho × 1.33 m de alto × 23.5 cm de fondo. Mide 3.56 m de argolla a argolla y la cuerda se vence 20.9 cm [CÁLCULO de su cuarto]. El modelo empieza a 82.6 cm del piso (lo más bajo de la ropa).
- **Qué lo hace reconocible.** Cada prenda por cómo cae: la mezclilla se quiebra en las rodillas, la camisa jala desde los hombros y la sábana se vence entre sus pinzas.
- **Huella de uso y su causa.** Quedó arriba una tanda de ropa del día; los dos calcetines giran distinto.
- **Qué le falta según la revisión.** Director (39): en la orilla de abajo de la sábana, dos dobleces cruzan por encima de la costura en vez de doblarla. Astra dudó si la sábana pesa lo suficiente en el centro.
- **Lo que se ve al girarlo.** Se sostiene en los 16 dibujos. Por detrás (135° a 225°) la sábana es una hoja lisa: su doblez y sus pliegues solo se dibujaron del lado de enfrente. De canto (90° y 270°) es una tira enredada.
- **Fuentes que ya citaba su cuarto.** Fichas de pinzas, algodón y mezclilla (Lidl Estonia), pantalones tendidos (Milieu Centraal) y la foto de calcetines de Gerry Dincher (Wikimedia Commons). Ver `prueba_astra_lavanderia/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 4.06 % en promedio entre cuadros seguidos (máximo 18.67 %, cuadro 52). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py tendedero
```
