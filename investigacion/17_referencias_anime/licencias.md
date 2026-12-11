# Condiciones de las referencias de estudio

Consulta del 5 de diciembre de 2026. El [inventario por archivo](fuentes.csv) conserva autor u obra, enlace oficial, fecha de descarga, tamaño y huella SHA-256. Las hojas de contacto se hicieron en gris para la inspección dentro del proyecto. Los originales se conservan como se descargaron.

## Studio Ghibli

- El estudio permite descargar y usar las imágenes de sus galerías bajo la condición «常識の範囲でご自由にお使いください» («úsenlas libremente, dentro del sentido común»). El proyecto las guarda para estudiar los fondos y los objetos y extraer observaciones y medidas con su cita. El material se queda en la carpeta privada de investigación y queda fuera del catálogo, la producción, la publicación y el entrenamiento. [Anuncio de la colección](https://www.ghibli.jp/info/013344/) · [Obras y galerías](https://www.ghibli.jp/works/) · [Reglas aprobadas del proyecto](derechos_y_metodo.md).
- El sitio oficial anuncia **1 278 imágenes**. [MEDIDO] El [listado comprobado a partir de cada galería](plan_ghibli.csv) contiene 1 278 enlaces repartidos entre 26 obras con galería. Los 1 178 de la instrucción corresponden a la tanda histórica. En agosto de 2023 se añadieron 50 de *Earwig y la bruja*, y la galería de *El niño y la garza* muestra hoy 50, frente a las 14 anunciadas en 2023. [Portada oficial con el total](https://www.ghibli.jp/?vm=r) · [Adición de Earwig](https://www.ghibli.jp/info/013762/) · [Primer anuncio de El niño y la garza](https://www.ghibli.jp/info/013772/) · [Galería vigente de El niño y la garza](https://www.ghibli.jp/works/kimitachi/).
- *Earwig y la bruja* figura en el inventario porque forma parte de la galería. Para comparar dibujo 2D y bordes pintados conviene tomarla como una referencia de producción 3D. [Cronología oficial de Studio Ghibli](https://www.ghibli.jp/chronology/).

## Fondos independientes y dibujo técnico

- **Classroom 002**, midnight68. La página del autor etiqueta el conjunto como CC0 1.0. Se guardan sus seis archivos BMP y JPEG enlazados en la sección de descargas. [Ficha del autor](https://opengameart.org/content/classroom-002) · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
- **Free Kitchen Interior Backgrounds**, The Outlander. La página del autor declara CC0 y acceso gratuito. Se usan las cuatro imágenes enlazadas por la galería del autor. La página informa la licencia y la utilidad de los fondos. La técnica de producción es [DATO NO VERIFICADO]. [Ficha del autor](https://the-outlander.itch.io/free-kitchen-interior-backgrounds).
- **Visual Novel House Backgrounds**, Spiral Atlas. El autor publica el archivo ZIP ordinario con licencia CC BY 3.0. Se guardan los fondos JPEG del paquete y se conserva su atribución. Crédito para citar el material: «Visual Novel House Backgrounds, Spiral Atlas, CC BY 3.0». Las miniaturas son reducciones en gris. [Ficha del autor](https://opengameart.org/content/visual-novel-house-backgrounds) · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
- **Drawing of Chair**, Nicholas Gorid, *Index of American Design*, National Gallery of Art, ficha 16285. El museo marca el archivo como dominio público y ofrece la descarga directa. Las vistas de construcción sirven como control técnico para distinguir qué aristas aporta la geometría. [Ficha y descarga en el museo](https://www.nga.gov/artworks/16285-drawing-chair).

Los fondos independientes aportan ejemplos de espacios y objetos cotidianos. En el índice los identificadores `L` corresponden a los fondos libres y al dibujo de Gorid, y `G` a las imágenes de Studio Ghibli. Para aprender cómo acabó los objetos un equipo de anime, la muestra de Ghibli se consulta por separado.

## Cómo repetir T86 desde la raíz del estudio

- Galería oficial: `python -I -B -X utf8 investigacion/17_referencias_anime/traer_referencias.py ghibli --minutos 36`. Continúa desde el inventario y espera un segundo entre archivos. Cualquier 403 o 429 de la descarga de Ghibli deja un aviso local y detiene la corrida.
- Fondos de autores independientes: `python -I -B -X utf8 investigacion/17_referencias_anime/traer_referencias.py libres`. Con ambos procesos detenidos, consolidar con `python -I -B -X utf8 investigacion/17_referencias_anime/traer_referencias.py unir`.
- Hojas: `python -I -B -X utf8 investigacion/17_referencias_anime/armar_indice.py hojas --incluir-parcial`. El [cuaderno visual](observaciones_visuales.txt) conserva las observaciones de Codex y los códigos de cada área.
- Índice: `python -I -B -X utf8 investigacion/17_referencias_anime/armar_indice.py indice`. Comprobación local: `python -I -B -X utf8 investigacion/17_referencias_anime/armar_indice.py verificar`.
