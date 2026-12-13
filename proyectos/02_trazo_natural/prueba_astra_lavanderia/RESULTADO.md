# La lavandería de la casa · Encargo 39

[Vista desde la entrada](lavanderia_1.png) · [Vista alta](lavanderia_2.png) · [Las seis piezas en 18 ángulos](proceso/angulos_finales.png) · [Antes y después de la lavadora](antes_despues_lavadora.png)

[DECISIÓN DE DISEÑO] Abrí el frente como en el baño. En la primera toma se ve cómo cuelga la ropa y por dónde vuelve el desagüe del lavadero. En la segunda se ven los seis lomos del tallador y la pileta. La ventana y la maceta quedan a la izquierda en ambas.

| Pieza | Qué mirar | Tres vistas |
|---|---|---|
| Tendedero | La sábana cae doble, la mezclilla se quiebra en las rodillas y la camisa tira desde los hombros. Los dos calcetines giran distinto. | [Frente](tendedero/01_frente.png) · [Costado](tendedero/02_costado.png) · [Alta](tendedero/03_arriba.png) |
| Lavadero | El canto grueso tiene dos mellas. Las dos salidas se reúnen debajo del concreto. | [Conjunto](lavadero/01_frente.png) · [Tubería](lavadero/02_costado.png) · [Tallador](lavadero/03_arriba.png) |
| Lavadora | Conservé la carga frontal de la casa para poder doblar ropa encima sin levantar una tapa bajo el tendedero. | [Frente](lavadora/01_frente.png) · [Lámina](lavadora/02_costado.png) · [Alta](lavadora/03_arriba.png) |
| Cubeta | Borde vuelto, pico y asa de alambre apoyada en el plástico. | [Frente](cubeta/01_frente.png) · [Pico](cubeta/02_costado.png) · [Fondo](cubeta/03_arriba.png) |
| Escoba | El mango toca el muro y las cerdas se abren más de un lado. | [Frente](escoba/01_frente.png) · [Costado](escoba/02_costado.png) · [Alta](escoba/03_arriba.png) |
| Canasta | La manga cuelga sobre el borde. Los huecos dejan ver el interior. | [Frente](canasta/01_frente.png) · [Asa](canasta/02_costado.png) · [Alta](canasta/03_arriba.png) |

**Lo que aún me hace dudar** es si la sábana transmite suficiente peso en el centro. En la toma baja el borde del lavadero tapa el tallador. Para comparar las máquinas amplié la [vista previa de 480 × 480 del catálogo](../catalogo_objetos/lavadora_frontal/vista_previa.png). Por eso el dibujo anterior se ve menos nítido. Igualé la altura aparente y omití las mangueras en la comparación.

### Comprobaciones

- **APROBADA** la [revisión en grande y en recortes](REVISION.md). Tinta negra sobre blanco, con suavizado en los bordes. Las seis piezas tienen tres vistas de al menos 1600 px por lado. Las dos vistas del cuarto de 1920 × 1080 salen de [un solo montaje](escena.py).
- **APROBADA** la prueba de paso. [CÁLCULO] En un cuarto de 3.56 × 2.22 m, el círculo de 60 cm completa diez rutas. Hay 1.52 m libres delante del lavadero y 66.6 cm entre el tendedero y la canasta en planta.
- **APROBADA** la revisión de apoyos, ocho pinzas y cuatro conexiones al muro. [CÁLCULO] La cuerda se vence 20.9 cm. [Medidas y cámaras](camaras.json). Se comprobó la geometría del dibujo. La circulación real de agua queda fuera de la prueba.
- **APROBADA** la [repetición en CPU](repeticion_20261212_090728_102752/camaras.json). Los 21 PNG y el archivo de cámaras coinciden byte por byte. Usé un procesador lógico y dejé la GPU deshabilitada para el programa.
- **NO EJECUTADA** la valoración del usuario. La decisión visual es suya.

### Fuentes y repetición

Consulté las fichas y descripciones de fotos de [ropa tendida](https://commons.wikimedia.org/wiki/File:Behold_-_Flickr_-_Gerry_Dincher.jpg), [lavaderos de concreto](https://materialescortes.com.mx/lavadero-de-concreto-con-pileta) y los demás objetos. La vista directa de las fotos externas quedó **BLOQUEADA**. Miré las imágenes disponibles en el estudio. [Criterio previo y fuentes por pieza](CRITERIO.md) · [Lecciones para otros cuartos](RECETA_4.md)

Desde la raíz del estudio, `python -I -B proyectos/02_trazo_natural/prueba_astra_lavanderia/generar.py` crea otra carpeta. Con `--comprobar` revisa la entrega sin escribir. [Programa](generar.py) · [Comprobaciones](control.py)
