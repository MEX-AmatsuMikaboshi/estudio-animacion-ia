# Jarro cerámico alto

- **Medidas de referencia.** La taza alta recta de Lillie Ceramics mide 120 mm de altura y 100 mm de diámetro en la boca. Su capacidad publicada es de 375 ml. [Lillie Ceramics, jarro alto recto](https://lillieceramics.com/products/mug).
- **[DECISIÓN DE DISEÑO]** El dibujo usa esos dos tamaños exteriores. La pared mide 6 mm, el fondo 9 mm y el asa es un tubo de 11,2 mm de grosor con arco alto. El interior se definió para el dibujo. **[CÁLCULO]** El hueco hasta el borde es de 675 ml.
- **Construcción.** Levantar el cilindro exterior desde la base. Abrir el cilindro interior a partir del fondo. Unir ambos bordes en la boca y anclar en la pared los dos extremos del asa.

La hoja muestra −20°, 0° y 72°. La cámara da una vuelta a 0°, otra a 72° y termina casi encima. [MEDIDO] El centro del fondo se ve en 0 de 8 vistas a 59° y en las 8 a 72°. [Examen](RESULTADO.md) · [Datos por vista](examen.json) · [Comparación de alturas](examen_altura.json).

```powershell
python -B -I proyectos/02_trazo_natural/catalogo_objetos/taza/generar.py proyectos/02_trazo_natural/catalogo_objetos/taza_jarro/guion.json --salida proyectos/02_trazo_natural/catalogo_objetos/taza_jarro
```

Este comando repite la comparación entre alturas.

```powershell
python -B -I proyectos/02_trazo_natural/catalogo_objetos/taza_jarro/comprobar_altura.py
```
