# T68 · Reacción en cadena en la cocina

Un balón rueda por la cocina y golpea la pata de una silla. La silla se desliza y alcanza con la otra pata un vaso de plástico. El vaso se vuelca, da un salto corto y rueda hasta tocar el costado del refrigerador.

[Ver el corto](reaccion_en_cadena.mp4) · [Guion y cortes](GUION.md) · [Guion gráfico](guion_grafico.png) · [Medidas del corto](medidas.json)

[Pasillo](tira_pasillo.png) · [Golpe](tira_golpe.png) · [Vuelco](tira_vuelco.png) · [Llegada al refrigerador](tira_rueda.png) · [Silencio](tira_silencio.png)

| Contacto | Momento | Qué se comprobó |
|---|---:|---|
| Balón con la silla | 4,00 s | El balón toca la cara lateral de la primera pata y retrocede 84 mm. |
| Silla con el vaso | 4,50 s | La segunda pata alcanza el vaso a 115 mm del suelo, cerca de la boca. La silla completa un desplazamiento de 170 mm. |
| Vaso con el piso | 5,18 s | La malla llega al plano del piso durante el vuelco. El rebote despega 30,6 mm según el vértice que queda más cerca del suelo. |
| Vaso con el refrigerador | 11,50 s | El vaso toca dentro de los bordes del panel lateral y se retira 19 mm hasta quedar quieto. |

**APROBADA · Contactos y apoyos.** [MEDIDO] En 2 271 instantes, las tres separaciones de impacto fueron cero dentro de la tolerancia y ningún apoyo atravesó el piso. Frente al resto del mobiliario comprobado, la menor separación por un eje fue de 16,3 mm. Se midió el balón como esfera y se usaron las cajas del esqueleto de la silla y los vértices del vaso para los demás contactos.

**APROBADA · Exportación.** [MEDIDO] El video dura 15,75 s y tiene 378 fotogramas a 24 fps en 1920 × 1080. Se comprobaron 189 pares de exposición en gris neutro y 33 081 769 comparaciones de visibilidad sin desacuerdos en los 89 dibujos renderizados.

**Revisión visual de Codex.** En las tiras se ve el balón llegar a la pata y separarse cuando la silla empieza a moverse. El vaso pasa de vertical a inclinado y se separa un poco del piso durante el rebote. En el cuarto plano se junta con el canto del refrigerador, da un pequeño retroceso y queda a su lado. El último encuadre deja a la vista la silla desplazada y los dos objetos en reposo.

[DECISIÓN DE DISEÑO] Se adelantó el refrigerador y se dejó un pasillo a ras de suelo para poder ver quién impulsa a quién. Los desplazamientos de impacto se animaron a mano con curvas de velocidad, y el salto del vaso sigue una parábola. La prueba mide dónde y cuándo hay contacto. Las fuerzas, la fricción y la deformación quedan fuera de esta versión. [Estudio de la caída del vaso en T62](../../nivel_12_peso_en_movimiento/tres_vasos/RESULTADO.md)

## Regeneración

Desde la raíz del estudio, en CPU. `--guion` genera el guion gráfico y `--medidas` comprueba los contactos. El comando completo genera el montaje y las tiras. Conserva los planos ya codificados si se interrumpe.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_15_corto/reaccion_en_cadena/generar.py
```
