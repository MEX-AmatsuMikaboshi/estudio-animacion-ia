# El baño de la casa · Encargo 37

[Vista desde la entrada](bano_1.png) · [Vista alta](bano_2.png) · [Antes y después del lavabo](antes_despues_lavabo.png) · [Los doce ángulos juntos](proceso/holgura/conjunto.png)

[DECISIÓN DE DISEÑO] Abrí la pared de entrada como en una maqueta para ver el mismo baño desde las dos cámaras. El espejo ovalado y la maceta junto a la ventana recuerdan a la [recámara](../prueba_astra_recamara/recamara_2.png). El espejo devuelve parte de la toalla en la primera toma y la cenefa en la segunda. Omití la línea de la esquina en el reflejo y varias juntas del piso en el centro del paso.

| Pieza | Qué mirar | Tres vistas de 1800 × 1800 |
|---|---|---|
| Excusado | La taza sobresale del pie. La tapa levantada deja ver la palanca. | [Frente](excusado/01_frente.png) · [Costado](excusado/02_costado.png) · [Alta](excusado/03_arriba.png) |
| Lavabo | La porcelana vuelve al pedestal. Hay dos cepillos de distinto largo y un jabón gastado. | [Frente](lavabo/01_frente.png) · [Costado](lavabo/02_costado.png) · [Alta](lavabo/03_arriba.png) |
| Regadera | La cortina recogida deja ver la salida, las dos llaves y la coladera. | [Frente](regadera/01_frente.png) · [Costado](regadera/02_costado.png) · [Alta](regadera/03_arriba.png) |
| Toalla | La tela da la vuelta a la barra y una punta queda más abajo. La banda sigue los dobleces. | [Frente](toalla/01_frente.png) · [Costado](toalla/02_costado.png) · [Alta](toalla/03_arriba.png) |

En la comparación dibujé la taza y la llave con el mismo giro, elevación y ancho aparente por columna. Para la fila de arriba ejecuté en memoria el [guion anterior](../catalogo_objetos/lavabo/guion.json) con su programa. El espejo, el pedestal y las cosas de uso diario aparecen en las vistas completas.

**Lo que aún me hace dudar** es si la toalla parece húmeda o solo mal colgada. Desde arriba, las ondas de la cortina aún se ven algo uniformes.

### Comprobaciones

- **APROBADA** la revisión a tamaño completo y en recortes. Guardé [las pasadas y correcciones](REVISION.md). Los dibujos llevan tinta negra sobre blanco, con suavizado en los bordes.
- **APROBADA** la comprobación de los 15 PNG, los apoyos, el reflejo y un único montaje para ambas cámaras de 1920 × 1080. [Medidas y cámaras](camaras.json).
- **APROBADA** la prueba de paso en planta. [CÁLCULO] En 3 × 1.95 m quedan 126.5 cm delante del excusado, 83 cm de piso seco frente a la regadera y 64 cm de entrada con la cortina recogida. Un círculo de 60 cm llega a los cuatro destinos, contando el tapete como pisable y el escalón como franqueable. Es una prueba del dibujo.
- **APROBADA** la [repetición en CPU](repeticion_20261212_040717_026957/camaras.json). Los 15 PNG y el archivo de cámaras coincidieron byte por byte.
- **NO EJECUTADA** la valoración del usuario. La decisión visual es suya.

### Fuentes y repetición

Miré directamente el [baño de Spiral Atlas, CC BY 3.0](https://opengameart.org/content/visual-novel-house-backgrounds), la recámara y el [lavabo del catálogo](../catalogo_objetos/lavabo/hoja_vistas.png). Para los productos consulté fichas y descripciones indexadas de las fotos. El acceso directo a esas fotografías quedó **BLOQUEADO**. En [el criterio previo](CRITERIO.md) están las URL por pieza y las decisiones. Todas las líneas nuevas salen del modelo y la pluma programada.

Desde la raíz del estudio, `python -I -B proyectos/02_trazo_natural/prueba_astra_bano/generar.py` crea otra carpeta. Añade `--comprobar` para revisar los archivos existentes. [Programa](generar.py) · [Montaje](escena.py) · [Lecciones para otros cuartos](RECETA_3.md)
