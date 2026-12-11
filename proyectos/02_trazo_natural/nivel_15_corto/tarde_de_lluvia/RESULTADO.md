# T57 y T58 · Tarde de lluvia

## T58 · Corte pulido

[DECISIÓN DE DISEÑO] Los dos hilos que cuelgan del alero llevan más peso de línea. A tamaño reducido se distinguen mejor de la lluvia que cruza el encuadre. En el montaje breve, el agua tiene tiempo de soltarse del borde antes de que la ventana de la recámara tome el relevo. La comparación simultánea deja ver que el corte breve llega a la cortina mientras la otra versión todavía sostiene el alero. El movimiento de la cortina y la vela se conserva cuadro por cuadro. [Corto pulido](pulido/tarde_de_lluvia_pulido.mp4) · [Comparación en video](pulido/comparacion_de_ritmo.mp4) · [Comparación en PNG](pulido/comparacion_de_ritmo.png).

**Montaje y continuidad · APROBADAS.** [MEDIDO] El alero dura 2,83 s frente a 4 s. La entrada a recámara pasa de 7,25 s a 6,08 s y el corto queda en 21,58 s. Los otros cinco planos coinciden en sus 450 cuadros decodificados. El alero se lee en los 34 dibujos y sus comprobaciones de visibilidad coinciden en 504 680 muestras. El corto suma 518 cuadros a 1080p, con 259 pares de cuadros idénticos y gris neutro. [Medidas del pulido](pulido/medidas.json).

Para regenerar el pulido desde la raíz del estudio en CPU, con el MP4 de T57 presente:

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_15_corto/tarde_de_lluvia/pulir.py
```

## T57 · Montaje original

Una tarde cambia al empezar a llover. En la calle se forman charcos y el agua cae del alero. Dentro, el aire mueve el paño y apaga la vela. La escena acaba en la cocina con un vaso lleno y el vapor de una taza. [Video completo](tarde_de_lluvia.mp4) · [Guion gráfico](guion_grafico.png) · [Fuentes](FUENTES.md).

Las tiras muestran ocho dibujos por plano. [01 Calle](tiras/01_calle.png) · [02 Alero](tiras/02_alero.png) · [03 Recámara](tiras/03_recamara.png) · [04 Mecha](tiras/04_mecha.png) · [05 Vaso](tiras/05_vaso.png) · [06 Taza](tiras/06_taza.png).

## Continuidad

- [DECISIÓN DE DISEÑO] Los dos planos de calle comparten el reloj de la lluvia de T55. Se reflejaron ambos encuadres para que la deriva de las gotas se lea hacia la derecha, como las gotas de detrás del vidrio y el desplazamiento del paño en la recámara.
- [DECISIÓN DE DISEÑO] La recámara abre con la ventana y la cama en cuadro. El corte a la mecha conserva la misma acción y ocurre con la llama inclinada. En la cocina se puso la taza sobre la cubierta junto a la tarja. El cambio de plano conserva la taza, el nivel del vaso y la fase del vapor.
- [DECISIÓN DE DISEÑO] El cielo cubierto se sugiere con la lluvia y reflejos cortos. Los tres espacios comparten línea neutra y la misma tinta, con el contraste puesto en los objetos y en los efectos del plano.

## Comprobaciones

- **Exportación · APROBADA.** [MEDIDO] 22,75 s, 1 920 × 1 080 y 546 cuadros a 24 cuadros/s. Los 273 pares de cuadros son idénticos y la crominancia es neutra en todos los cuadros. [Registro del montaje](medidas.json).
- **Visibilidad de los cuatro planos dibujados para el corto · APROBADA.** [MEDIDO] 48 922 613 comparaciones sin desacuerdos. El alero escurre en los 48 dibujos de su detalle y hay lluvia visible por el vidrio en los 30 de la recámara. El vaso y la taza se leen en los 108 dibujos de cocina. [Registro del montaje](medidas.json).
- **Apoyos en la cocina · APROBADA.** [MEDIDO] El agua sube 92 mm y queda 24 mm por debajo del borde del vaso. El margen de la taza hasta el canto de la cubierta es de 83,66 mm. El error de apoyo redondeado es 0 mm para el vaso y la taza. [Registro del montaje](medidas.json).
- **Lectura visual.** Los hilos del alero son finos. En el acercamiento a la vela se ve el humo despegarse de la mecha. Al cambiar a la última toma, el vaso sigue lleno y el vapor de la taza continúa subiendo.

## Regeneración

Desde la raíz del estudio, en CPU. La calle reutiliza el video de T55 y el detalle de la mecha reutiliza el de T56. El programa genera los demás planos a partir de sus piezas y guías.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_15_corto/tarde_de_lluvia/generar.py
```
