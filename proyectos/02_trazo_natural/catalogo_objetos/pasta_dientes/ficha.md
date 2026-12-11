# Tubo de pasta de dientes con tapa de rosca

- **Medidas de referencia.** Lisson publica 35 mm de diámetro y 178 mm de longitud para un tubo laminado de pasta de dientes de 100 g con tapa de rosca. BOOM ilustra una opción octogonal para otro tubo de pasta de 35 mm. [Ficha de Lisson](https://www.lissonpackaging.com/100gplastic-toothpaste-laminated-tubes-packaging-9844.html) · [Catálogo de BOOM](https://www.boom-packing.com/toothpaste/).
- **[DECISIÓN DE DISEÑO]** El dibujo toma 178 mm como longitud total. Usa un sello de 51 mm de ancho, 2,4 mm de espesor y 6 mm de alto. En 50 mm pasa de la franja plana al cuerpo redondo. El cuello mide 16 mm de diámetro y la tapa octogonal mide 29 mm entre vértices y 20 mm de alto. Las medidas del sello, el cuello y la tapa son [SIN VERIFICAR] [DATO NO VERIFICADO] para el producto de referencia.
- **Construcción.** Unir secciones redondas y ovaladas desde el cuello hasta el sello plano. Estrechar el hombro hacia el cuello y montar la tapa. La tapa queda cerrada en este giro y la pasta permanece dentro.

La hoja reúne ocho ángulos a cada altura de −24°, 10° y 52°. El video dibuja primero el tubo trazo a trazo y después da una vuelta completa a 10° y otra a 52°. [Examen](RESULTADO.md) · [Datos por vista](examen.json).

Desde la raíz del estudio:

```powershell
python -B -I proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/pasta_dientes/guion.json
```
