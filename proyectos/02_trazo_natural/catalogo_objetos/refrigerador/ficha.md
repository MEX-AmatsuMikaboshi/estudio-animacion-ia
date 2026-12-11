# Refrigerador con congelador superior

- **Medidas publicadas.** El Whirlpool WRT318FZDW tiene 29¾ pulgadas de ancho, 65⅜ pulgadas hasta el techo del gabinete y 28⅞ pulgadas de profundidad sin puertas. [Dimensiones de Whirlpool](https://www.whirlpool.com/content/whirlpoolv2/en_us/compare.WRT318FZDW.html).
- **[DECISIÓN DE DISEÑO].** El gabinete del dibujo conserva esas dimensiones. Tiene puertas lisas de 60 mm, asas verticales, entrepaños y bisagras a la izquierda. El espesor, la separación interior y los tiradores corresponden al dibujo.
- **Construcción.** Armar primero los costados, la trasera y los entrepaños. Anclar cada puerta y sus tiradores al mismo eje vertical. Cada apertura tiene un parámetro independiente entre 0° y 90°. Se pueden fijar, por ejemplo, `apertura_enfriador_grados` en 60 y `apertura_congelador_grados` en 40.

[MEDIDO] Se comprobaron 91 posiciones de cada puerta, con eje fijo y 3 mm de holgura mínima frente al gabinete. La vista de prueba usa 60° en la puerta inferior y 40° en la superior. [Vista abierta](apertura.png) · [Prueba de apertura](verificacion_apertura.json) · [Examen, hoja y giro](RESULTADO.md).

Desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/refrigerador/guion.json
```
