# Salón de clases

El fondo está dibujado en línea gris a 1920 × 1080. La cámara mira desde atrás, al lado del pasillo central. Las ventanas y los pliegues de las cortinas enmarcan el pizarrón. En el primer plano se distinguen la veta de los tableros y los cantos de las sillas. Al fondo, los pupitres convergen y dejan libre el centro de la composición.

[Fondo](salon.png) · [Medidas](medidas.json) · [Catálogo escolar](../../catalogo_objetos/INDICE.md#duodécima-tanda--salón-de-clases) · [Caída del borrador](../../nivel_14_efectos/gis/RESULTADO.md).

## Cómo se construyó

- La academia Yoyogi describe el dibujo de fondo en línea como plano de referencia para el guion gráfico y el layout. En una entrevista con Maxon, el equipo de J.C.STAFF explica cómo parte de volúmenes 3D sencillos y alinea el encuadre con el layout antes de dibujar detalles. El encuadre y las proporciones del cuarto son decisiones de diseño del estudio. [Yoyogi, arte de fondos en línea](https://apps.yoani.co.jp/EventDetail?selectedID=a1uRB000003eYqrYAE) · [J.C.STAFF, sección de construcción y layout 3D](https://www.maxon.net/ja/article/j.c.staff-improving-the-efficiency-of-animation-backgrounds-and-working-on-new-expressions).
- [DECISIÓN DE DISEÑO] El piso, los marcos y las filas comparten la misma perspectiva. El tablero de madera lleva unas pocas vetas, el bastidor de metal tiene contornos delgados y los pliegues de la cortina terminan en un dobladillo curvo. La mano local entinta las guías con el perfil digital vigente.
- [MEDIDO] Los 16 juegos de pupitre y silla apoyan en el piso. En 496 comparaciones por pares, la holgura mínima en planta entre muebles vecinos fue de 51,9 mm. El detalle de visibilidad del fondo está en las medidas.
- [MEDIDO] El fondo final tuvo 443 492 comprobaciones de visibilidad sin desacuerdos. El verificador del catálogo decodificó los cuatro videos escolares, confirmó que cambiar el ancho modifica cada dibujo y comprobó que las cuatro vueltas regresan a la misma imagen. [Verificación de las fichas](../../catalogo_objetos/verificacion.json).

Desde la raíz del estudio ejecuta este comando.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_9_fondos/salon/escena.py
```
