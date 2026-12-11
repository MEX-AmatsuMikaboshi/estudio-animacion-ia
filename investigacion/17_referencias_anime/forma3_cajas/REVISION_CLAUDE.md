# Revisión de Claude de las 24 referencias de Codex 29 (2026-12-08)

**Cómo se revisó.** Claude no miró las imágenes (regla del proyecto: las imágenes las mira la visión local, y esa usa la GPU).
- Se comprobó que cada archivo exista y se midió su tamaño en píxeles.
- Se leyó lo que Codex anotó de cada imagen en `seleccion.csv`.
- Se comprobaron las licencias:
  - las 3 de Wikimedia Commons, con su API: las tres dicen **CC0**;
  - Openclipart (todo es de dominio público) y Kenney (CC0): por lo que publican esos sitios.
- **Lo que se ve en cada dibujo no se comprobó.**

## Resultado

| Grupo | Ids | Veredicto |
|---|---|---|
| Dibujos de mueblistas profesionales (The Met, CC0) | L0023 ropero, L0024 ropero | **Sirven.** Son diseños profesionales con línea, pero de frente: falta la profundidad. |
| Ghibli, pintados sin contorno | G0850 cómoda, G0328 alacena, G0459 librero | **Sirven** para las medidas y para ver qué se simplifica. No sirven para las líneas, porque no tienen contorno. |
| Clipart con línea (Openclipart, aficionados) | L0027, L0041 microondas; L0029, L0030 cajas; L0033 televisión; L0037 lavadora | **Sirven con cautela.** Son buenos para el volumen y los cantos, pero no son de profesionales: sus reglas de línea no cuentan como regla profesional. |
| Clipart sin línea | L0025 cómoda (color plano), L0038 lavadora (sombreada) | Sirven solo para el volumen. |
| Fondos de novela visual (renders 3D, CC BY 3.0) | L0013 refrigerador, L0015 buró | Sirven solo para el volumen. |
| Modelos de juego de Kenney | L0026, L0028, L0031, L0032, L0034, L0035, L0036, L0039, L0040 | **Se descartan.** Miden de 36 a 105 px: no alcanza para reconstruir nada. |

## Qué falta
- Quedan **15 útiles de 24**. Solo 5 son de profesionales: 2 mueblistas y 3 de Ghibli.
- Faltan dibujos profesionales **con línea y en 3/4** (de esquina), que son los que enseñan los cantos.
- Se quedan sin ninguna referencia que sirva para las líneas: refrigerador, buró, mueble de televisión y librero.
- **Propuesta de Claude:** un segundo encargo a Codex, acotado a:
  1. buscar más cajas en las 1,278 imágenes de Ghibli que ya tenemos, porque solo usó 3;
  2. buscar dibujos de mueblistas de dominio público en 3/4 (The Met, Cooper Hewitt, Rijksmuseum, todos CC0);
  3. buscar fondos con línea de Pepper&Carrot (CC BY).
  Además, que la visión de Codex confirme lo que dice de cada imagen.

## Segunda búsqueda (Codex 30), revisada el 2026-12-08

- Llegaron **16 nuevas**: 8 de Ghibli (pintadas, de 400 a 825 px el objeto) y 8 de museo. De Pepper&Carrot no hubo ninguna.
- **Licencias comprobadas** con la API del Met: las 7 del Met (L0042 a L0048) son de dominio público.
  - Son láminas de **los dibujos de Chippendale**, un mueblista profesional del siglo XVIII, con línea.
  - L0049 (Cooper Hewitt) no se comprobó y su autor no está confirmado: [SIN VERIFICAR].
- Todos los archivos existen y tienen el tamaño que dice el CSV. Las imágenes no las miró Claude (misma regla que arriba).
- **Total útil para la forma 3: 31.** Hay buen material profesional de librero (8), ropero (5), alacena y cómoda.
- **Siguen sin referencia profesional:** caja de cartón, buró, mueble de televisión y lavadora. Se aceptan con referencias de aficionados, marcadas así, para no frenar la forma 3.
- **Para empezar:** el librero L0045 (Chippendale, con línea) y la alacena G0334 (Ghibli).
