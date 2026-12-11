# T56 · Una vela en la recámara

El bajo de la cortina se levanta y se corre hacia la derecha. La llama responde desde la mecha, se afina casi horizontal y se apaga. El humo primero sale unido a la mecha y después se separa en segmentos finos. En la toma se ve solo la parte baja de la cortina. [Video](vela.mp4) · [Tira de ocho dibujos](tira.png) · [Cuadro a 1080p](vela.png) · [Entrada del catálogo](../../catalogo_objetos/vela/ficha.md).

- **Apoyos · APROBADA.** [MEDIDO] El platito toca la cubierta con un error de 0 mm. En la primera colocación sobresalía 5,975 mm. Se movió 31 mm hacia el centro del buró y ahora su canto queda a 25,025 mm del borde más cercano. La geometría de la cera es fija.
- **Movimiento de la cortina · APROBADA.** [MEDIDO] En 309 instantes el desplazamiento máximo fue de 110,68 mm y los anclajes no se movieron. En 23 poses se buscaron intersecciones de la cortina consigo misma y con muebles, cortinero y pared. Se detectaron cero.
- **Salida y visibilidad · APROBADA.** [MEDIDO] 6,50 s, 156 cuadros a 24 cuadros/s, 78 dibujos en pares idénticos. El video es de 1920 × 1080 y de gris neutro en todos los cuadros. Hubo 26 033 449 comparaciones de visibilidad sin discrepancias. Se registró llama en 34 dibujos y humo en 36.
- **Ritmo · [DECISIÓN DE DISEÑO].** El soplo empieza a mover la cortina a 1,45 s, la llama desaparece a 2,83 s y el hilo de humo empieza a 2,96 s. La lámpara se retiró de este encuadre para que la vela sea el centro del plano. [Fuentes](FUENTES.md) · [Registro del programa](medidas.json).

Desde la raíz del estudio, en CPU.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_14_efectos/vela/generar.py
```
