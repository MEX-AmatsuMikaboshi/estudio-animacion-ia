# Rincón de lavandería · T31

[Fondo en línea v2 a 1920 × 1080](lavanderia.png) · [Cesta](../../catalogo_objetos/cesta_ropa/ficha.md) · [Lavadora](../../catalogo_objetos/lavadora_frontal/ficha.md) · [Medidas del fondo](medidas.json).

[DECISIÓN DE DISEÑO] El rincón doméstico reúne los dos objetos con una repisa de madera, tres toallas dobladas y una ventana. Las juntas del piso y unas líneas finas de contacto ayudan a colocar los objetos. En la primera prueba, el borde inferior cortaba la cesta. Abrí el ángulo de cámara y añadí un control de margen para mostrarla completa.

[MEDIDO] El punto más bajo de cada objeto está a 0 mm del piso. Los volúmenes quedan separados lateralmente por 145 mm. El encuadre deja un margen mínimo de 70,7 px a la cesta y 191,8 px a la lavadora. Los dos métodos de visibilidad coincidieron en 54 618 comparaciones. [Escena y medición](escena.py).

En la imagen final la cesta cabe entera y deja ver su interior. Su reborde se cruza en el dibujo con la esquina inferior izquierda de la lavadora, que queda detrás. El aro de la puerta destaca y algunas esquinas del reborde de la cesta se ven más oscuras.

La prueba de regeneración quedó APROBADA. Al repetir el comando, el PNG y el archivo de medidas conservaron el mismo SHA-256.

Regeneración desde la raíz del estudio

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_9_fondos/lavanderia/escena.py
```
