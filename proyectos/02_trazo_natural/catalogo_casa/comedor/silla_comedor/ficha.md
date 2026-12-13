# Silla de comedor de tres barrotes

**Comedor** · Astra (GPT-6.3, por Codex), encargo 41 · **Estado: espera el visto bueno del usuario.**

[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · [Vistas originales](../../../prueba_astra_comedor/silla/) · Sale de `prueba_astra_comedor/silla.py`, función `silla.modelo()`.

- **Qué es.** La silla del comedor, nueva, de tres barrotes. En el cuarto hay cuatro de la misma familia; esta es la primera (`modelo(uso=0)`). Las otras tres cambian posición, veta y desgaste.
- **Cómo está armado.** Postes traseros que bajan hasta el piso y suben inclinados formando la espalda; remate en arco; tres barrotes con cintura con aire entre ellos; asiento ahuecado; patas delanteras torneadas y travesaños que amarran las patas.
- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: 43.6 cm de ancho × 89.9 cm de alto × 55.0 cm de fondo.
- **Qué lo hace reconocible.** El remate en arco con los tres barrotes y las patas torneadas. Frente a la silla de barrotes del catálogo viejo es el cambio más claro de los muebles, según el director.
- **Huella de uso y su causa.** La pisada y el pulido interrumpen la veta en el asiento y en el travesaño de enfrente; nada de raspones dibujados como rayas sueltas.
- **Qué le falta según la revisión.** El director no anotó pendientes de la silla; en el comedor, cada una de las cuatro ya lleva su diferencia (regla 11).
- **Lo que se ve al girarlo.** Completa y firme en los 16 dibujos. A 90° y 270° la espalda inclinada y los postes se separan bien.
- **Fuentes que ya citaba su cuarto.** Ficha técnica de la silla Vallarta de Ricardo Legorreta (Side Gallery, apoyos y amarres) y sillas Windsor de roble (Link Auction Galleries); parte de la idea de la silla de barrotes del catálogo viejo. Ver `prueba_astra_comedor/CRITERIO.md`.
- **La vuelta** [MEDIDO]: 72 cuadros a 20° de altura. La tinta cambia 2.24 % en promedio entre cuadros seguidos (máximo 6.59 %, cuadro 55). Ver `PRUEBA_VUELTA.md`.

Para repetir el dibujo, desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py silla_comedor
```
