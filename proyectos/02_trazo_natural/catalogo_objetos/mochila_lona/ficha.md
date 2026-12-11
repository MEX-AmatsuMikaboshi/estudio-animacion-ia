# Mochila de lona medio vacía

La ficha B1201 de Bokhari da **350 mm de ancho, 120 mm de fondo y 400 mm de alto** para su mochila grande de lona de algodón. Se tomó esa escala para el cuerpo de esta mochila. El bolsillo, el asa y los tirantes sobresalen del cuerpo. [Bokhari, ficha técnica B1201, p. 1](https://bokhari.no/wp-content/uploads/B1201-Backpack.pdf#page=1).

[DECISIÓN DE DISEÑO] Primero se construye el cuerpo: la parte baja conserva su volumen y la lona cede hacia dentro por encima del bolsillo. Después se colocan el bolsillo redondeado, dos tirantes y el asa. Los dos cierres llevan tirador y dientes entre líneas finas. Las puntadas quedan junto a la base, el bolsillo y el cierre curvo. Los pliegues cortos se concentran alrededor de la parte hundida. El hundimiento máximo de 25 mm pertenece al modelo. [YKK, catálogo técnico, esquema de las partes del cierre](https://lyncs.ykkfastening.com/PDF/Fastening_HP.pdf#page=4).

La hoja tiene 24 dibujos a tres alturas. El video gira una vez cerca de la altura del objeto y una vez desde más arriba. [Hoja](hoja_vistas.png) · [Giro](vuelta.mp4) · [Tira](tira.png) · [Resultado](RESULTADO.md).

Regeneración desde la raíz del estudio

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/mochila_lona/guion.json
```
