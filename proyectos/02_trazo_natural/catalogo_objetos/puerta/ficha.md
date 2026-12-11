# Puerta de interior con hoja abatible

- **Medidas de referencia.** JELD-WEN publica 30 pulgadas como ancho habitual de paso y 80 pulgadas de alto y 1⅜ pulgadas de grosor como medidas comunes de las hojas interiores. Schlage ofrece el pomo con el eje a 2⅜ o 2¾ pulgadas del canto. [JELD-WEN, medidas de puertas](https://www.jeld-wen.com/en-us/discover/reference/standard-door-sizes) · [Schlage, pomos interiores](https://www.schlage.com/en/home/products/knobs.html).
- **[CÁLCULO]** Las medidas elegidas para la hoja equivalen a 762 × 2 032 × 34,925 mm. El centro del pomo queda a 60,325 mm del canto exterior.
- **[DECISIÓN DE DISEÑO]** El marco tiene jambas de 48 mm y 115 mm de fondo. La holgura es de 4 mm a cada lado y arriba y 12 mm al piso. El pomo mide 54 mm de diámetro y queda a 960 mm de altura. Son medidas del dibujo [SIN VERIFICAR] [DATO NO VERIFICADO] para un producto real.
- **Construcción.** Levantar las dos jambas, unirlas con el dintel y colocar la hoja en el vano. La hoja y los dos pomos giran juntos alrededor del eje vertical del canto de bisagra. `apertura_grados` acepta de 0° a 90° con las dimensiones de este guion.

La hoja y el video muestran la puerta a 36° de apertura. La cámara gira primero a 7° de altura y vuelve a girar a 54°. [Examen](RESULTADO.md) · [Datos por vista](examen.json).

```powershell
python -B -I proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/puerta/guion.json
```
