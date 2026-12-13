# La entrada y el patio

**[1 · Hacia la puerta](patio_1.png) · [2 · Desde el umbral](patio_2.png)** · [Las dos a 480 px](proceso/cierre/lectura.png)

[DECISIÓN DE DISEÑO] La tarde quedó a medias. Hay una taza al lado del cuaderno abierto. De dos aviones de papel, uno sigue en la mesa y el otro llegó al piso. Junto a la reja quedó el patín del diablo. Al dar la vuelta se ve la calle por encima de la barda.

## Qué se dibujó

- [Antes y después de la puerta](antes_despues_puerta.png). Reconstruí la anterior desde su guion y dibujé ambas a la misma altura en el papel. La nueva lleva tableros, marco, [chapa](proceso/cierre/chapa.png), [tres bisagras](proceso/cierre/bisagras.png) y escalón.
- [Puerta y plantas en tres ángulos](proceso/cierre/angulos_1.png). El [hule](hule/) va en barro, la [malamadre](cinta/) en una lata reutilizada y el [nopal](nopal/) en un cuenco. Hay vistas [juntas](macetas/) y por separado.
- [Riego, muebles, tapete y bote en tres ángulos](proceso/cierre/angulos_2.png). La [manguera](manguera/) se sigue desde la llave hasta la punta. Usé las medidas del catálogo para la [mesa](mesa/) y el [bote](bote/). Completé el patio con la [silla](silla/) y el [tapete](tapete/).

**Qué sigue sin convencerme.** A 480 px el avión de la mesa se confunde con las juntas de la madera y la flor del nopal casi desaparece. Se ven mejor en [la mesa ampliada](proceso/cierre/mesa.png) y [la flor desde arriba](proceso/cierre/flor.png). El juicio visual queda en manos del usuario.

## Comprobaciones

- **APROBADA** la repetición en CPU. Coinciden byte por byte los 33 PNG y [camaras.json](camaras.json). Las dos cámaras comparten el mismo modelo a 1920 × 1080. Cada uno de los diez grupos tiene tres vistas de al menos 1620 px en su lado corto. Solo hay tinta negra sobre blanco, con suavizado de bordes.
- **FALLIDA** la entrada a 51°. **APROBADA** a 56° tras ajustar también la vuelta junto a la manija. [CÁLCULO] El disco de 60 cm completa [cinco recorridos](proceso/cierre/paso.png). Se comprobaron los apoyos y el hueco para las piernas. La manguera conserva 24 mm de diámetro en 2861 secciones. Hay 2137 a ras del piso.
- **BLOQUEADA** la vista directa de las fotos externas. Consulté las fichas y descripciones enlazadas en [criterio y fuentes](CRITERIO.md). Sí vi la entrada y los exteriores de [Spiral Atlas](https://opengameart.org/content/visual-novel-house-backgrounds) y las referencias locales de la galería oficial de Ghibli. Ningún dibujo incorpora píxeles de referencia.
- **NO EJECUTADA** una simulación del cuerpo al sentarse. La prueba mide espacio y distancias.

[Correcciones y pruebas](REVISION.md) · [Receta para exteriores](RECETA_7.md) · [Montaje y cámaras](escena.py)

## Cómo repetirlo

Desde la raíz del estudio, este comando dibuja en otra carpeta y compara los archivos con la entrega. Para revisar sin volver a dibujar, añadir `--comprobar`.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_astra_patio/generar.py
```
