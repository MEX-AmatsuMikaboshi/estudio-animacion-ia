# Referencias de anime y medidor v1

5 de diciembre de 2026

Encontramos **1 300 imágenes** para estudiar objetos y fondos por área. Probamos el medidor sobre **tres sillas, una mesa y tres tazas**. En la silla, el asiento fue la parte que quedó más lejos del modelo. Para ver cómo se traducen las observaciones al dibujo, abre primero la [comparación de nuestros tres objetos](../estudio_referencias/reglas_v1/lamina.png).

## Qué material reunimos

[MEDIDO] **1 278 imágenes de 26 obras de Studio Ghibli** y **22 archivos de otras fuentes**, revisados en **28 hojas de contacto**. Cada imagen se cuenta una sola vez por su área principal, aunque contenga varios objetos. [Lámina del inventario](inventario_por_areas.png) · [Índice de objetos y fotos de origen](../../../investigacion/17_referencias_anime/indice.md) · [Verificación del inventario](../../../investigacion/17_referencias_anime/verificacion_T86.txt) · [Galerías oficiales de Ghibli](https://www.ghibli.jp/works/)

| Área principal | Ghibli | Otras fuentes | Total |
|---|---:|---:|---:|
| Cocina | 43 | 5 | 48 |
| Comedor | 59 | 2 | 61 |
| Baño | 7 | 1 | 8 |
| Recámara | 75 | 2 | 77 |
| Sala | 42 | 1 | 43 |
| Escuela | 71 | 6 | 77 |
| Tienda | 23 | 0 | 23 |
| Calle | 118 | 2 | 120 |
| Estación | 40 | 0 | 40 |
| Jardín o campo | 353 | 0 | 353 |
| Otro | 447 | 3 | 450 |
| **Total** | **1 278** | **22** | **1 300** |

## Condiciones de uso

- Ghibli ofrece las imágenes con la condición de usarlas «dentro del sentido común». En este proyecto, las referencias de anime se usan para mirar y medir. Los recortes de objetos se guardan en la carpeta privada de estudio. Al catálogo pueden pasar medidas y observaciones con su fuente. La producción y el entrenamiento de la mano y el juez usan material propio o autorizado para ese fin. [Condición oficial de Ghibli](https://www.ghibli.jp/info/013344/) · [Acuerdo de uso del proyecto](../../../investigacion/17_referencias_anime/derechos_y_metodo.md)
- [MEDIDO] Los otros archivos son **6** imágenes de aula de Midnight68 (CC0), **4** fondos de cocina de The Outlander (CC0), **11** fondos de casa de Spiral Atlas (CC BY 3.0, con crédito) y **1** dibujo técnico de silla de Nicholas Gorid (dominio público). La ficha de The Outlander declara asistencia de IA. Estos archivos amplían las referencias de espacios y construcción. Las medidas de dibujo de anime de esta prueba salen de las escenas de Ghibli. [Inventario de los 22 archivos](../../../investigacion/17_referencias_anime/fuentes_libres.csv) · [Licencias y fichas de origen](../../../investigacion/17_referencias_anime/licencias.md) · [Declaración de The Outlander](https://the-outlander.itch.io/free-kitchen-interior-backgrounds)

T87 comprobó el uso de fondos pintados y de capas separadas para objetos que se animan. En una imagen fija, un borde puede verse por el cambio entre dos zonas pintadas. Medimos grosor solo cuando se distingue una línea. T87 también localizó el aviso original de CODA sobre aprendizaje automático en Sora 2 y el reportaje de utilería de *Ochibi-san*. La lista de empresas firmantes y el aumento exacto de tamaño de la vajilla siguen como [DATO NO VERIFICADO]. [Comprobaciones y fuentes de T87](../../../investigacion/17_referencias_anime/comprobaciones.md)

## Cómo quedó el medidor v1

En cada lámina, mira el recorte, las líneas detectadas, nuestro modelo encima y los tramos clasificados. Se ajustaron el punto de vista y el tamaño en pantalla con las proporciones del modelo fijas. La distancia media de encaje se expresa como porcentaje del ancho de cada objeto en pantalla. Un porcentaje menor indica que las líneas del modelo y las detectadas en la imagen quedaron más cerca. [Método y medidas](../estudio_referencias/medidor_v1/RESULTADO.md)

| Objeto | Láminas privadas en gris | Distancia media de encaje [MEDIDO] |
|---|---|---:|
| Silla | [Kiki · madera con línea](../../../investigacion/17_referencias_anime/estudios/revision_T91/G0256.png) · [Kiki · silla pintada](../../../investigacion/17_referencias_anime/estudios/revision_T91/G0254.png) · [Arrietty · silla parcialmente tapada](../../../investigacion/17_referencias_anime/estudios/revision_T91/G0319.png) | 5,7 % en tres sillas |
| Mesa | [Porco Rosso · mesa de playa](../../../investigacion/17_referencias_anime/estudios/revision_T91/G1129.png) | 2,7 % en una mesa |
| Taza | [Kiki · taza izquierda](../../../investigacion/17_referencias_anime/estudios/revision_T91/G0267.png) · [Arrietty · taza izquierda](../../../investigacion/17_referencias_anime/estudios/revision_T91/G0339A.png) · [Arrietty · taza delantera](../../../investigacion/17_referencias_anime/estudios/revision_T91/G0339B.png) | 3,4 % en tres tazas de dos fotogramas |

- **Silla.** [MEDIDO] Por zonas, el asiento se separó **10,4 %** del ancho en promedio, las patas **7,7 %** y el respaldo **4,7 %**. El encaje deja abiertas las causas de cada diferencia. Pueden influir la forma del mueble, las partes tapadas o las líneas que detectó el programa. [Resultados por zona y procedencia](../estudio_referencias/medidor_v1/RESULTADO.md)
- **Grosor y redondeo.** [MEDIDO] En una sola silla se pudieron medir los dos grosores. El contorno resultó **1,23 veces** el grosor de la línea interior. En dos respaldos se vieron esquinas redondeadas. La muestra sirve para diseñar una prueba con nuestros dibujos. [Medidas de línea y de esquinas](../estudio_referencias/medidor_v1/medidas.json)

## Lo que probamos en nuestros dibujos

[DECISIÓN DE DISEÑO] En la **silla** se redondeó la esquina superior del respaldo, se quitó el tramo corto que llegaba a esa punta y se dio más peso al contorno. En la **mesa** se reforzó el perímetro del tablero para distinguirlo del canto interior. En la **taza** se afinó un **28 %** el grosor nominal de la línea interior de la boca. Cada par se dibujó con la misma cámara y el mismo modelo. La propuesta se probó en una vista por objeto y queda para revisión visual. [Comparación privada con recortes](../../../investigacion/17_referencias_anime/estudios/lamina_propuesta_T89_privada.png) · [Reglas y observaciones que las motivaron](../estudio_referencias/reglas_v1/reglas_aprendidas.md)

El inventario y las siete láminas grises del medidor se regeneran desde la raíz del estudio.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/revision_2026-12-05/generar.py
```

[Comprobación del inventario, las imágenes y los enlaces locales](verificacion.txt)

## Esperan tu aprobación

- **Propuesta T89.** Revisa si te gusta el contorno más firme de los muebles, el respaldo redondeado y el borde interior más fino de la taza. [Comparación de dibujos propios](../estudio_referencias/reglas_v1/lamina.png)
- **Medidor v2 (T90).** Decide si arrancamos con las sillas y dejamos que el modelo pruebe distintos altos de asiento, grosores de patas e inclinaciones de respaldo para cada dibujo. [Tarea T90](../bucle/TAREAS.md)
- **Línea de T70.** Decide si prefieres el ajuste de grosor en la taza, la silla y la sala. [Antes y después](../nivel_8_linea_limpia/contra_humanos/antes_y_despues.png)
- **Esquinas de T77.** Revisa el remate de la pata trasera de la silla y el borde de la alfombra. [Comparación ampliada](../nivel_8_linea_limpia/contra_humanos/esquinas/antes_y_despues.png)
- **Maniquí del perro (T60).** Decide si usamos ese esquema para construir el maniquí y probar el giro y la caminata. [Hoja de construcción](../../../investigacion/14_trazo_natural/perro/construccion_perro.png) · [Propuesta](../../../investigacion/14_trazo_natural/perro/PROPUESTA.md)
- **Más referencias.** Revisa si vale la pena investigar los permisos de las fuentes pendientes o comprar alguna edición oficial. [Fuentes pendientes](../../../investigacion/17_referencias_anime/pendientes_para_el_usuario.md) · [Opciones de compra](../../../investigacion/17_referencias_anime/para_comprar.md)
