# T59 · El árbol con viento y la margarita con lluvia

## Árbol

En la tira se ve cómo una ráfaga empuja la copa hacia la derecha y después la deja volver. La base se queda en su sitio. La copa alta responde antes que la mayoría de las masas laterales. [Video](arbol.mp4) · [Tira de ocho dibujos](arbol_tira.png).

[DECISIÓN DE DISEÑO] El mismo campo de movimiento dobla tronco, ramas y masas de follaje. Se distingue el peso al conservar firme la base, retrasar las puntas y mover el follaje por masas. El campo preserva las uniones y los solapes con los que ya estaba construido el árbol.

**Flexión y uniones · APROBADAS.** [MEDIDO] La punta del tronco se desplaza 41 mm. Las cuatro ramas principales se doblan 96–119 mm entre su base y su punta y las dos horquetas, 139–144 mm. El pico del tronco es a 1,13 s, el de las ramas principales a 1,73–1,79 s y el de las horquetas a 1,85–1,88 s. El centro de cada masa de follaje se desplaza entre 78 y 198 mm. La base queda en 0 mm de desplazamiento y las uniones visibles quedaron sin huecos en los 49 dibujos. El campo conserva el orden lateral con una derivada mínima de 0,260 en la malla de control de 193 instantes. [Medidas del árbol](arbol_medidas.json).

## Margarita

La gota cae por el lado derecho, toca el pétalo y se divide en trazos cortos. En el dibujo de 1,42 s el pétalo ya ha bajado y el tallo se arquea. Luego rebota un poco hacia arriba y vuelve a descansar. En la segunda exportación el encuadre es más cercano y una línea de suelo corta toca el pie del tallo. [Video](margarita.mp4) · [Tira de ocho dibujos](margarita_tira.png).

**Contacto, flexión y regreso · APROBADAS.** [MEDIDO] La gota toca el pétalo 14 a 1,25 s, con 0 mm de error en el punto de impacto. En 1 544 muestras del agua sobre la malla de la flor, el menor margen antes del impacto fue 12,80 mm y el menor margen al salir fue 0 mm en el contacto. El pétalo se dobla 19,19° y rebota 6,61° más allá del reposo. La parte alta del tallo se desplaza 113 mm y su apoyo queda en 0 mm de desplazamiento. La flexión local conserva el sector del pétalo con error inferior a una millonésima de milímetro. [DECISIÓN DE DISEÑO] El golpe y su respuesta se exageraron para leerlos en pocos dibujos. [Medidas de la margarita](margarita_medidas.json).

**Exportaciones · APROBADAS.** [MEDIDO] Cada video tiene 98 cuadros a 24 cuadros/s y 1 920 × 1 080, con 49 pares idénticos y gris neutro. **Naturalidad medida frente a trazos humanos · BLOQUEADA.** Para esa prueba faltan trazos humanos comparables con tiempo y posición por punto. [Referencias humanas del escalón 3](../referencia_humana/RESULTADO.md).

## Regeneración

Ejecuta cada comando por separado desde la raíz del estudio. Los videos se dibujan en CPU. [Fuentes](FUENTES.md).

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/escalon_3_organico/peso/generar.py arbol
python -I -B -X utf8 proyectos/02_trazo_natural/escalon_3_organico/peso/generar.py margarita
```
