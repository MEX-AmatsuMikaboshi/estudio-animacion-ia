# Trastero con vitrina

**Comedor** · Astra (GPT-6.3, por Codex), encargo 41 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_astra_comedor/vitrina/) · Sale de `prueba_astra_comedor/vitrina.py`, función `vitrina.modelo()`.

- **Qué es.** El trastero del comedor: cuerpo bajo de cajones y puertas, y encima una vitrina de puertas de vidrio con la loza que se usa.
- **Cómo está armado.** Cuerpo de madera con patas de bola, dos cajones al alcance de la mano y dos puertas de tablero abajo; cornisa, repisas entre costados y dos puertas altas acristaladas con bisagras y tiradores. Adentro, platos con pie (unos parados, otros apilados), tazas con las orejas giradas y una sopera con tapa.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 1.16 m de ancho × 1.92 m de alto × 58.4 cm de fondo. Las repisas van a 866, 1142 y 1440 mm del piso (constante `BALDAS` de `vitrina.py`).
- **Qué lo hace reconocible.** La loza vista a través de las puertas de vidrio, con huecos entre familias de piezas.
- **Huella de uso y su causa.** Una hoja de vidrio quedó un poco abierta: se sacó algo para la comida.
- **Qué le falta según la revisión.** Director (41): el vidrio ensucia las cosas chicas en el cuarto (escaloncitos en las repisas, el asa de la sopera en rayitas); los dos platos parados tienen casi la misma flor y las dos puertas de abajo la misma veta ondulada, una frente a la otra como paréntesis.
- **Lo que se ve al girarlo.** Completo en los 16 dibujos. Aquí el vidrio no desvía lo de atrás: ese desvío lo hace solo la escena del comedor, así que en la hoja la loza se ve limpia. La espalda y los costados son tableros lisos; a 90° y 270° la hoja abierta se ve de canto.
- **Fuentes que ya citaba su cuarto.** Vitrina Jalisco (Mueble Descanso), cristalero de pino (Brillante) y loza Ánfora (catálogo 2021, p. 34); Ghibli *Kiki* 028 (majo028) y *El regreso del gato* 050 (baron050), solo observadas. Ver `prueba_astra_comedor/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 3.86 % en promedio entre cuadros seguidos (máximo 19.31 %, cuadro 16). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py vitrina
```
