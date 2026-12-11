# Florero de cuello estrecho

Base circular, cuerpo con barriga, hombros, cuello y boca abierta con pared interior.

## Medidas

El florero BERÄKNA de vidrio tiene 18 cm de alto y 15 cm de diámetro, como referencia de tamaño. [IKEA, artículo 203.279.45](https://www.ikea.com/mx/es/p/beraekna-florero-vidrio-incoloro-20327945/).

[DECISIÓN DE DISEÑO] Alto de 185,6 mm, diámetro máximo de 115,2 mm y boca de 59,2 mm de diámetro exterior. [SIN VERIFICAR] [DATO NO VERIFICADO] Espesores y medidas internas del producto publicado.

## Orden de construcción

1. Subir desde la base mientras se abre la barriga y reducir el radio para formar el cuello.
2. Abrir la boca y bajar por la pared interior hasta el fondo.
3. Girar ese perfil alrededor del eje y pasar el contorno y los aros visibles a la mano. [Perfiles de T26](../../nivel_4_3d/revolucion/guiones.py).

## Regenerar o hacer una variante

Edita pares `[radio, altura]` del perfil en milímetros. Conserva el orden exterior → boca → interior y actualiza los índices de anillos si agregas puntos. Guarda una copia del guion y usa una carpeta de salida para la variante. Desde la raíz del estudio, este comando regenera las vistas, la vuelta y el examen en CPU. Añade `--solo-hoja` para ver primero un cambio de proporciones.

```powershell
$p = 'proyectos/02_trazo_natural/catalogo_objetos'
python -B -I "$p/generar.py" "$p/florero/guion.json"
```

[Guion editable](guion.json) · [Hoja de 24 vistas](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Examen](RESULTADO.md).
