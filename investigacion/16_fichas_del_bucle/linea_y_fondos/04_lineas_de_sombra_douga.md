---
id: linea.sombra_douga
titulo: Líneas de sombra del dōga (影線) en un dibujo sin color
tipo: regla
etapa: douga
roles: [dibujante, revisor, director]
nivel: intermedio
estado: borrador
relaciones:
  - parte_de: linea.de_computadora
  - se_relaciona_con: linea.grosor_y_puntas
  - se_relaciona_con: fondos.lugares
  - se_relaciona_con: cabeza.luz_sombra_giro
etiquetas: [sombra, 影線, 色トレス, 影塗り, ウラヌリ, luz, layout, douga, acabado, 仕上げ, sin_color]
fuentes: [NAFCA 5・6級動画注意事項 pp. 1-3, Nippon Animation y CELSYS TIPS 1420 §5 y §7, Suzuki Ishizaki Suzuki 2022 p. 60, Production I.G entrevista SSS, Toei Animation reclutamiento producción, prueba T67]
---

# Líneas de sombra del dōga (影線) en un dibujo sin color

En el anime, el dibujante de dōga no pinta la sombra: **marca con una línea de otro color dónde empieza**, para que el departamento de acabado sepa dónde poner el tono más oscuro. Esta ficha explica esa convención y cómo la probó el bucle en T67 con **líneas grises discontinuas**, porque el estudio todavía trabaja **sin color**.

## Qué es una línea de sombra

- **Fuente confirmada.** NAFCA, *アニメータースキル検定 5・6級動画注意事項*, p. 1:
  - la línea principal (実線) va en negro, con lápiz B o 2B;
  - las líneas de color (色トレス) van con lápiz de color borrable: **la sombra en azul y el brillo en rojo**.
- La línea de sombra marca **el borde de una zona** que cambiará de tono al colorear. No es la sombra pintada.
- Nota de nombres: el bucle la llama 影線 y llama 影指定 a la indicación de qué zona va oscura. El documento de NAFCA usa 色トレス para las líneas de color y 影塗り o ウラヌリ ("pintar por detrás") para la indicación.

## Por qué la indicación va por detrás de la hoja

- **Fuente confirmada.** NAFCA, pp. 1–2: la indicación de color de las sombras se pinta **en el reverso** de la hoja de dōga. Si se pinta por delante, el escáner la junta con la línea y acabado ya no puede pintar. Se pinta suave, con colores claros, por partes, y sin que se transparente.
- **Fuente confirmada.** NAFCA, pp. 2–3: ejemplos de la misma hoja por delante (表) y por detrás (裏).
- La idea de fondo: **la línea de dibujo y la indicación de sombra viajan separadas**, para que una no ensucie a la otra.

## Cómo se conserva en digital

- **Fuente confirmada.** CELSYS (cuenta oficial), «7. In-betweening Process», serie *Fundamentals of Digital Animation Work*, basada en el método digital de Nippon Animation (CLIP STUDIO TIPS 1420):
  - **§5** (líneas de color): las líneas de color se dibujan en capas propias, por ejemplo la capa «Red» y la capa «Blue» de la paleta de celdas de animación.
  - **§7**: los números del intercalado y el "pintado por detrás" se hacen en la capa **«Shadow»**, que es una capa de borrador; al exportar a Paintman (el programa de acabado) aparece como capa que no se puede editar.
- En digital, el reverso de la hoja se vuelve **una capa aparte**.

## Quién decide de dónde viene la luz

- **Fuente confirmada.** Suzuki Hiroyuki, Ishizaki Tomokazu y Suzuki Yasuo, «商業アニメーション制作における「レイアウト」工程の調査と美術教育への応用», boletín de Kanazawa College of Art n.º 66, 2022, p. 60. El director Yonebayashi Hiromasa explica a sus alumnos que el **layout es el plano de obra** con instrucciones para arte, dibujo, acabado y fotografía; que no hace falta colorearlo; y que en él se dibuja solo lo que arte y dibujo deben compartir, **como la dirección de la luz, con una flecha**.
- **Fuente confirmada.** Production I.G, entrevista sobre *Ghost in the Shell: S.A.C. Solid State Society*: el director de arte Takeda Yūsuke hizo **láminas de iluminación** que aclaraban la posición de la fuente de luz y fueron útiles a los directores de episodio y a los supervisores de animación.
- **Fuente confirmada.** Toei Animation, página de reclutamiento, «Animation Production»: el **diseño de color** fija los colores base y los de cada escena; la **indicación de color** da los colores concretos por corte; el **acabado** (仕上) los aplica a los dibujos de dōga.
- [DECISIÓN DE DISEÑO] Reparto para este estudio: la dirección fija la luz en el layout; el genga sitúa las sombras; el dōga pasa la indicación al limpiar e intercalar. Ruta: `proyectos/02_trazo_natural/nivel_8_linea_limpia/sombras/FUENTES.md`.

## Cómo lo hizo el estudio (T67)

- [DECISIÓN DE DISEÑO] Una **luz fija** que viene de arriba, de la izquierda y del fondo de la sala. Las líneas de sombra son **trazos grises discontinuos**, dibujados por la mano en una **pasada aparte**. El dibujo base y el encuadre no cambian.
- [CÁLCULO] En la **taza**, el límite de la sombra está donde la luz queda **rasante** (de canto) sobre la pared curva: la marca baja desde debajo del labio hacia el pie, del lado del asa.
- [CÁLCULO] En la **silla y la sala**, cada pieza se proyecta en la dirección de la luz sobre dos planos que reciben la sombra (el piso y la cara de arriba de la alfombra); se dibuja el borde de la unión de esas proyecciones. Las líneas tapadas se quitan con la misma prueba de visibilidad de la línea principal.
- [MEDIDO] 157 marcas entintadas entre los tres ejemplos; 13 101 comparaciones de visibilidad con cero desacuerdos; los píxeles negros de la línea principal no cambiaron.
- [MEDIDO, observación del bucle] En la sala el contraste de la sombra es **más tenue** que en los objetos sueltos. Los puntos débiles son los huecos pequeños de las proyecciones y donde la sombra coincide con una junta del piso.
- Lectura por una persona: **NO EJECUTADA**.
- Ruta: `proyectos/02_trazo_natural/nivel_8_linea_limpia/sombras/RESULTADO.md`.

## Por qué gris y no azul

- [DECISIÓN DE DISEÑO] El usuario pidió **sin color por ahora** (`VISION_DEL_ESTUDIO.md`, 2026-12-02). Por eso el bucle usa gris discontinuo en lugar de azul. Cuando llegue el color, esa pasada corresponde a la capa de líneas azules (sombra) del dōga.
- Las líneas de brillo (rojo en NAFCA) **no** se probaron.

## Para el agente

- SI vas a marcar sombras ENTONCES primero confirma la dirección de la luz del layout y usa la misma para todos los objetos del plano.
- SI dibujas la línea de sombra ENTONCES hazla en una pasada o capa aparte, nunca mezclada con la línea negra.
- SI no hay color en la producción ENTONCES usa gris discontinuo y más fino que la línea principal. [DECISIÓN DE DISEÑO]
- SI la superficie es curva (taza, botella) ENTONCES la sombra empieza donde la luz queda rasante, no en el contorno.
- SI la sombra cae sobre el piso ENTONCES proyecta la pieza en la dirección de la luz y dibuja solo el borde de la proyección.
- SI un objeto tapa parte de la sombra ENTONCES corta la línea de sombra ahí, con la misma visibilidad que la línea principal.
- SI la línea de sombra coincide con una junta del piso ENTONCES muévela o márcala para revisión: se confunden.

## Errores comunes

- Sombra en la línea negra y con el mismo grosor: parece otro contorno.
- Cada objeto con una luz distinta.
- Sombra proyectada que no sale de la base del objeto (el objeto "flota").
- Línea de sombra visible a través de un mueble que la tapa.
- Rellenar la zona de sombra en la misma capa de la línea. Según NAFCA, la indicación de relleno va por detrás (o en su capa aparte) y el tono final lo pone acabado.

## Fuentes

| Fuente | Qué se usa | Estado |
|---|---|---|
| NAFCA, *アニメータースキル検定 5・6級動画注意事項*, pp. 1–3. https://nafca.jp/wp-content/uploads/2024/08/%E4%BD%9C%E7%94%BB%E6%B3%A8%E6%84%8F%E4%BA%8B%E9%A0%850916.pdf | Negro para la línea, azul para sombra, rojo para brillo; indicación por detrás para no escanearla | Confirmada el 2026-12-04 (leí el texto del PDF). Los nombres que usa son 色トレス y 影塗り/ウラヌリ, no 影線 ni 影指定 |
| CELSYS (ClipStudioOfficial), «7. In-betweening Process», basado en Nippon Animation, §5 y §7. https://tips.clip-studio.com/en-us/articles/1420 | Capas Red/Blue para las líneas de color; capa «Shadow» de borrador para el pintado por detrás | Confirmada el 2026-12-04 |
| Suzuki, Ishizaki y Suzuki, boletín de Kanazawa College of Art n.º 66, 2022, p. 60. https://kanazawa-bidai.repo.nii.ac.jp/record/687/files/2022-08%20%E9%88%B4%E6%9C%A8%E3%83%BB%E7%9F%B3%E5%B4%8E%E3%83%BB%E9%88%B4%E6%9C%A8.pdf#page=4 | Yonebayashi: la dirección de la luz va en el layout con una flecha | Confirmada el 2026-12-04 (leí el texto del PDF; la p. 60 impresa es la p. 4 del PDF) |
| Production I.G, entrevista sobre *S.A.C. Solid State Society* (producción: Nishimura Tomohisa, 西村知恭). https://www.production-ig.co.jp/works/ghost-in-the-shell-sac-sss/features/interview01.html | Láminas de iluminación de Takeda Yūsuke | Confirmada el 2026-12-04 (el texto dice que fueron "útiles" a dirección y supervisión; "orientaron" es un poco más fuerte) |
| Toei Animation, reclutamiento, «Animation Production» (色彩設計, 色指定, 仕上). https://recruit.toei-anim.co.jp/recruit_grad/production/ | Quién decide los colores y quién pinta | Confirmada el 2026-12-04 |

## Pendiente de verificar

- Lectura de las sombras por una persona: **NO EJECUTADA**.
- Una fuente de anime sobre cómo se marcan **sombras proyectadas en el piso** (no en personajes) en el dōga o en el fondo: [SIN VERIFICAR]. En el anime, la sombra de un mueble suele ir en el fondo pintado; eso no está comprobado aquí.
- Las líneas de brillo (rojas) no se probaron.
