# Lo que se espera, escrito antes de dibujar (2026-12-08)

Taza nuestra: `taza_nuestra.json` (86 mm de alto, boca de 90 mm, base de 70 mm, pared de 8 mm, asa baja y corta). [DECISIÓN DE DISEÑO]

## Regla 1: banda del labio (observada en Ghibli, G0339A/B)
- **A 0°:** no cambia nada, porque no se ve la boca.
- **A unos 20°:** es donde más debe notarse. Sin la regla, la banda de enfrente sale mucho más delgada que la de los lados. Con la regla, la de enfrente debe medir unas 0.65 veces la de los lados, como en el dibujo de referencia.
- **A unos 45°:** cambia poco o nada: desde ahí la perspectiva ya da una banda casi pareja (cálculo de `referencias_estudiadas.py`).
- **Riesgo:** con pared de 8 mm (no 10.8 como la de Arrietty) el efecto puede ser chico.

## Regla 2: unión del asa (decisión nuestra, no observada)
- **Con el asa hacia la cámara:** sin la regla, las líneas del tubo del asa terminan en el aire contra la taza (puntas abiertas). Con la regla deben quedar 0 puntas abiertas.
- **Con el asa de lado:** casi no cambia.

## Lo que no debe pasar
- Que encender una regla mueva las demás líneas.
