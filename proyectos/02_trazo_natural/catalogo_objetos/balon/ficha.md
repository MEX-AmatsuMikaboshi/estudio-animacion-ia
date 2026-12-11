# Balón de fútbol

Esfera, 12 pentágonos, 20 hexágonos y 90 costuras compartidas. [CÁLCULO] Los paneles resultan de truncar las aristas de un icosaedro y proyectar sus vértices sobre la esfera.

## Medidas

La Regla 2 fija una circunferencia de 68 a 70 cm. [CÁLCULO] Equivale a diámetros de aproximadamente 216 a 223 mm. [IFAB, Regla 2](https://www.theifab.com/es/laws/latest/the-ball/).

[DECISIÓN DE DISEÑO] Radio de 110,2 mm. El guion cambia el tamaño en la escena. El encuadre del catálogo vuelve a llenar el papel con la esfera al cambiar su radio.

## Orden de construcción

1. Situar la esfera y su contorno en perspectiva.
2. Construir los vértices de los paneles en la superficie y unirlos con costuras.
3. Recortar las costuras al pasar por el borde visible. La mano dibuja el contorno en dos arcos con el director v6. [Construcción de T22](../../nivel_4_3d/objetos_reales/balon/examen.py).

## Regenerar o hacer una variante

Edita `parametros.radio` en milímetros. Guarda una copia del guion y usa una carpeta de salida para la variante. Desde la raíz del estudio, este comando regenera las vistas, la vuelta y el examen en CPU. Añade `--solo-hoja` para ver primero un cambio de proporciones.

```powershell
$p = 'proyectos/02_trazo_natural/catalogo_objetos'
python -B -I "$p/generar.py" "$p/balon/guion.json"
```

[Guion editable](guion.json) · [Hoja de 24 vistas](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Examen](RESULTADO.md).
