# Receta: qué hizo más convincentes a los objetos

Una página. Todo es [DECISIÓN DE DISEÑO] salvo donde dice la fuente. Las fuentes de materiales y peso están en `investigacion/14_trazo_natural/materiales_y_peso/fuentes.md`.

## Lo que más cambió el resultado

1. **Armar el objeto como se fabrica.** El sofá ya no son bloques apilados: tiene patas, base, brazos, respaldo fijo y cojines sueltos. Las mesas tienen faldón, juntas, bloques de pata y entrepaño. Donde dos piezas se tocan o una se hunde en otra se dibuja la línea de contacto. Esto fue lo que más sacó a los muebles de "caja lisa".
2. **Grosor según la función de cada línea, no al azar.** Contorno de afuera 3.4 px; contorno de una pieza sobre otra, 2.4; canto entre dos caras que se ven, 1.75; costura o junta, 1.35; arruga o veta, 1.05, afinada en las dos puntas. Del lado de la sombra (abajo a la derecha) el contorno de afuera engrosa hasta 30 %. Que el contorno vaya más grueso y las arrugas finas lo muestra Miura Aki (CELSYS, §1). El lado de sombra es una decisión de diseño.
3. **Cero temblor al azar.** La línea es limpia, de computadora con puntas redondas. Lo "humano" sale de irregularidades con causa: el hundimiento donde se sienta la gente, el cojín vencido, los cojines chuecos, la esquina gastada y las cosas fuera de lugar.
4. **La tela empuja hacia afuera, también en los cantos.** El relleno comba el vivo, que deja de ser recto (v3). Las esquinas de los cojines decorativos quedan como "orejas", y de cada una sale una arruga corta. Aplastar conservando el volumen viene de Thomas y Johnston (ISBN 9780786860708); los pliegues que se abren bajo un apoyo, de Hogarth (ISBN 9780823015870).
5. **Detalle donde importa y descanso donde no.** La veta va solo en una o dos zonas (veta localizada, Miura Aki) y solo cuando la cara se ve bastante de frente. Vista de canto se volvía rayitas que parecían ruido. Las arrugas siguen la misma regla.
6. **Una línea fina no corre pegada a una gruesa.** Si una costura cae sobre la silueta, se quita en ese tramo completo y no se deja punteada. Así se corrigieron las rayitas sueltas de la v1 y la v2 del sofá.
7. **Alguien vive ahí.** Taza, control, revista chueca, revistas apiladas, plato con cuchara, comal, olla y trapo. Cada objeto está girado o corrido unos grados, nunca alineado.

## Lo que sirve para los demás objetos de la casa

- **Tapicería** (cama, sillón, buró acolchado): base + cojines sueltos, vivos que se comban, hundimiento con arrugas donde se usa, cojín vencido.
- **Telas que cuelgan** (cortina, toalla, cobija, trapo): lisa en el apoyo, pliegues que se abren hacia abajo, orilla ondulada y la orilla como línea más gruesa que el pliegue.
- **Madera** (ropero, cómoda, sillas, repisas): juntas entre tablas, veta agrupada solo de frente, cantos vivos con la punta redonda del trazo y una esquina gastada.
- **Lámina y aparatos** (refrigerador, lavadora, microondas): cantos redondeados en planta, panel separado de la puerta por una costura y ventana de vidrio con doble canto.
- **Vidrio** (ventanas, vitrinas, tapas): contorno más dos reflejos en diagonal. No tapa lo de atrás.
- **Siempre:** un objeto de uso por mueble, girado o corrido unos grados, y una causa escrita por cada irregularidad.

## Cómo repetirlo

```powershell
python -I proyectos/02_trazo_natural/prueba_claude_objetos/antes.py      # vistas del catálogo (solo lee)
python -I proyectos/02_trazo_natural/prueba_claude_objetos/generar.py    # todo lo nuevo, láminas y sala
python -I proyectos/02_trazo_natural/prueba_claude_objetos/comprobar.py  # tamaños, repetición y procesador
```
