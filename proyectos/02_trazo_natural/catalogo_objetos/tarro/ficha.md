# Tarro con tapa circular

Base redondeada, cuerpo, hombro, cuello corto y tapa cerrada. El dibujo representa el perfil exterior con la tapa puesta.

## Medidas

El frasco KORKEN de 1 l mide 16,5 cm de alto y 12 cm de diámetro. Sirve de referencia para la proporción general del tarro. [IKEA México, artículo 902.279.85](https://www.ikea.com/mx/es/p/korken-frasco-con-tapa-vidrio-incoloro-90227985/).

[DECISIÓN DE DISEÑO] Alto de 165 mm, diámetro del cuerpo de 120 mm y de la tapa de 116 mm. Los aros del cuello y de la tapa marcan sus transiciones. [SIN VERIFICAR] [DATO NO VERIFICADO] Espesores y capacidad del modelo dibujado.

## Orden de construcción

1. Ubicar la base y dar tamaño al cilindro del cuerpo.
2. Cerrar los hombros hacia el cuello y redondear el canto de la tapa.
3. Girar el perfil y pasar las aristas visibles a la mano.

## Regenerar o hacer una variante

Edita pares `[radio, altura]`. Los anillos fijan las tres líneas del cuello y los cantos de la tapa. Guarda una copia del guion y usa una carpeta de salida para la variante. Desde la raíz del estudio, este comando regenera las vistas, la vuelta y el examen en CPU. Añade `--solo-hoja` para ver primero un cambio de proporciones.

```powershell
$p = 'proyectos/02_trazo_natural/catalogo_objetos'
python -B -I "$p/generar.py" "$p/tarro/guion.json"
```

[Guion editable](guion.json) · [Hoja de 24 vistas](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Examen](RESULTADO.md).
