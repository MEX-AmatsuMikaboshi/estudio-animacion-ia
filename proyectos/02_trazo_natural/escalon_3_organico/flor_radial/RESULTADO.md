# T38 · Flor radial en línea limpia

[Hoja de ocho vistas](hoja_vistas.png) · [Cara a 1080p](muestra.png) · [Reverso a 1080p](reverso.png) · [Giro](giro_1080p.mp4) · [Tira del video decodificado](tira_video.png) · [Medidas](medidas.json)

Desde arriba se distingue el disco amarillo y las líneas finas de los pétalos. Desde abajo se ven los sépalos verdes alrededor del tallo y el reverso gris rosado. De perfil se aprecia cuánto se curvan las puntas. Las hojas del tallo se cruzan en pantalla al cambiar de ángulo y vuelven a separarse durante la vuelta.

[DECISIÓN DE DISEÑO] La flor es inventada. Los 14 pétalos varían en largo, ancho y curvatura. La guía circular fija sus posiciones y cada pétalo ocupa un sector alrededor del disco. En la primera vista se cruzaban algunos hombros y se veían líneas dobles junto al centro. Al limitar el ancho dentro de cada sector se separaron en la vista corregida. [Criterio](criterio.md) · [Guía circular y escorzo, California Native Plant Society, pp. 16 y 18–21](https://www.cnps.org/wp-content/uploads/2018/04/cnps-nature-journaling-curriculum.pdf#page=20)

| Prueba | Resultado |
|---|---|
| Anclaje y orden | **APROBADA.** [MEDIDO] Las 14 bases quedaron dentro del disco y todas las puntas conservaron el orden angular de sus bases. |
| Cara y reverso | **APROBADA.** [MEDIDO] Cada uno de los 14 pétalos mostró al menos 64 px² de cara entre 24 y 29 dibujos, y al menos 64 px² de reverso entre 28 y 48 dibujos. La cámara varió de −47° a 55° de altura. |
| Visibilidad | **APROBADA.** [MEDIDO] Cero desacuerdos en 4 320 puntos de detalle comparados por proyección y rayos 3D. |
| Mano y giro | **APROBADA.** [MEDIDO] 7 331 de 7 390 trazos interiores fueron de la mano. Se decodificaron los 98 cuadros a 1920 × 1080. Al completar la vuelta, los anclajes volvieron con 0 px de error y se repitió la imagen bruta. |
| Naturalidad de nivel | **NO EJECUTADA.** Falta una referencia humana de flores comparable. |

Regenera los archivos en CPU desde la raíz del estudio.

```powershell
python -I -B proyectos/02_trazo_natural/escalon_3_organico/generar_linea_limpia.py flor
```

## Referencia humana · vuelta 37

**BLOQUEADA** para los pétalos y sus dos caras. La categoría flower existe en Quick, Draw! (CC BY 4.0), pero no forma parte de la copia local. Los garabatos de reconocimiento tampoco dan vistas controladas de los pétalos. La próxima comparación requiere una flor dibujada por una persona en vista frontal, de canto y de reverso, con tiempo por punto. [Método, medidas y fuentes](../referencia_humana/RESULTADO.md).
