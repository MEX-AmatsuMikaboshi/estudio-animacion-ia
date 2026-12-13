# Puerta de la entrada

**Entrada y patio** · Astra (GPT-6.3, por Codex), encargo 42 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_astra_patio/puerta/) · Sale de `prueba_astra_patio/puerta.py`, función `puerta.modelo()`.

- **Qué es.** La puerta de la calle de la casa, vista por fuera, con su marco y su escalón.
- **Cómo está armado.** Hoja de dos tableros, el de arriba con arco rebajado, sobre un marco con cornisa. Tres bisagras con eje común, chapa con manija y cerradura, y un escalón de cemento que recibe las jambas.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 1.37 m de ancho × 2.39 m de alto × 1.49 m de fondo.
- **Qué lo hace reconocible.** Los dos tableros con molduras, la manija a la altura de la mano y la hoja entreabierta que deja pasar.
- **Huella de uso y su causa.** Desgaste cerca de la chapa y en la pisada; una mella en la orilla del escalón.
- **Qué le falta según la revisión.** El director no anotó pendientes de la puerta en el encargo 42; es la mejora más clara frente al catálogo viejo.
- **Lo que se ve al girarlo.** Completa en los 16 dibujos, por dentro y por fuera. A 315° la hoja queda escondida tras la jamba y casi solo se ve el marco.
- **Fuentes que ya citaba su cuarto.** Maderería El Cedro y Carpintería Ramos (catálogos de puertas); *Kiki* (majo006), solo observada, por los tableros y el cambio de piso. Ver `prueba_astra_patio/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 3.98 % en promedio entre cuadros seguidos (máximo 14.08 %, cuadro 18). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py puerta
```
