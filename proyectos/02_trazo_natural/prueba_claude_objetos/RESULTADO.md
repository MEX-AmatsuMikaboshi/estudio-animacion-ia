# Resultado de la prueba de Claude (encargo 34)

2026-12-11 · Claude Opus 5.5 por CLI, solo con el procesador. **Si convence o no, lo decide el usuario.**

**Abrir primero:** `lamina_antes_despues.png` y luego `sala.png`. Cada objeto tiene en su carpeta las 3 vistas grandes, `comparacion.png` (antes y después en las 3 vistas), `anterior/` (las vistas del catálogo) y `versiones/` (cada corrección, con `correcciones.png`).

## Alcance y tiempo

- Se entregan los cuatro objetos. El sofá y la mesa de centro tienen dos correcciones (v1 → v2 → v3). La mesa de comedor y la estufa, una (v1 sin objetos de uso → v2 con lo aprendido).
- Tardé unas 3 horas; el tope orientativo era de 2. Escribí el motor de dibujo desde cero (`motor.py`) en lugar de usar el del catálogo.
- `CRITERIO.md` se escribió después del primer intento del sofá, no antes (ver el aviso en ese archivo).
- Las imágenes `v1_*` se volvieron a generar con el motor ya corregido: las primeras, con costuras punteadas, se sobrescribieron.

## Lo que sigue sin convencer (lo vi a tamaño completo)

- **Sofá:** a la altura de los ojos, los cojines de respaldo todavía parecen un poco "paneles" con marco. El hundimiento del asiento se nota más desde arriba que de frente. La oreja de arriba del cojín de la derecha deja una puntita rara. Algunas líneas de contacto, donde el cojín se hunde en el asiento, salen cortadas.
- **Mesa de centro:** está bien armada pero es muy de catálogo. Todo es recto y nuevo salvo la esquina gastada, que casi no se ve.
- **Mesa de comedor:** el perfil de las patas torneadas lo inventé yo, sin una pata real medida. No tiene sillas.
- **Estufa:** a la altura de los ojos, la tapa de vidrio se lee como una tabla en blanco. Las parrillas están simplificadas. Los pliegues del trapo son demasiado parejos (salen de una onda regular).
- **Línea:** es limpia, sin temblor. En la lámina, la línea vieja se ve más gruesa porque se dibujó a 480 px y se agrandó a 1600; la nueva está pensada para 1600 px. En celdas chicas, como la hoja del catálogo de 236 px, la nueva se vería muy delgada.
- **Sala:** solo tiene sofá, mesa, tapete, ventana y zoclo. Le faltan la tele, una planta y la cortina para sentirse como un cuarto completo.

## Fuentes

- **Spiral Atlas**, *Visual Novel House Backgrounds* (CC BY 3.0, hay que darle crédito): `lounge.jpg` (sofá con cojines chuecos y orejas arrugadas; mesa de centro con taza, revista y control), `dining.jpg` (mesa con patas torneadas y faldón con moldura) y `kitchen.jpg`. https://opengameart.org/content/visual-novel-house-backgrounds
- **Ghibli, galería de libre uso (solo se miró: no se calcó ni se incluyó):** *Umi ga Kikoeru* 014 (cojines de respaldo como bultos blandos, mesa de centro con revista chueca), https://www.ghibli.jp/gallery/umi014.jpg · *Omoide Poroporo* 004 (mesa baja con taza y libreta fuera de lugar), https://www.ghibli.jp/gallery/omoide004.jpg · *Majo no Takkyūbin* 020 (ollas: borde de la tapa con línea doble, asas finas), https://www.ghibli.jp/gallery/majo020.jpg
- **Medidas reales.** Las tomé de los resúmenes del buscador, no abrí cada página [SIN VERIFICAR en la página]:
  - sofá de 3 plazas: H 85 × A 190 × F 90 cm, asiento a 40 cm de alto y 60 cm de fondo, Dunelm "Blake", https://dunelm.com/product/blake-curved-arm-jumbo-cord-standard-back-3-seater-sofa-1000215690; asiento de 43 a 48 cm de alto, Living Etc, https://www.livingetc.com/us/advice/sofa-dimensions
  - comedor para 6: de 150–180 × 90 cm y unos 75 cm de alto, Castlery, https://www.castlery.com/sg/blog/key-dining-table-measurements
  - estufa de piso de 76 cm y 6 quemadores, 91 cm de alto, Liverpool (Whirlpool WFR7400S), https://www.liverpool.com.mx/tienda/pdp/estufa-de-piso-a-gas-lp-whirlpool-76-cm-wfr7400s-de-6-quemadores/1086959964
  - mis medidas: sofá 1900 × 900 × 840, mesa de centro 960 × 560 × 440, comedor 1500 × 850 × 760, estufa 760 × 620 con la cubierta a 898 mm [DECISIÓN DE DISEÑO dentro de esos rangos].
- **Materiales y peso:** Hogarth (ISBN 9780823015870), Thomas y Johnston (ISBN 9780786860708), Miura Aki y shani_artist (CLIP STUDIO TIPS), según `investigacion/14_trazo_natural/materiales_y_peso/fuentes.md`. El asa en "D" de la taza sale de `estudio_referencias/reconstruccion_v1` (G0267).

## Comprobaciones

| Prueba | Estado | Cómo |
|---|---|---|
| Mismo objeto en las 3 vistas | APROBADA | un solo modelo 3D por objeto y tres cámaras; revisado a ojo |
| Mismo ángulo que el catálogo | APROBADA | mismo giro y altura que columnas de la hoja vieja; la cámara copia la del catálogo (pivote y radio del modelo viejo en `anterior/camara.json`) |
| Mismo tamaño en la comparación | APROBADA a ojo | misma cámara y mismo recorte; no medí el desfase en píxeles |
| Vistas de 1600 px o más y sala de 1920 × 1080 | APROBADA | `comprobaciones.json` |
| Se repite igual | APROBADA para una vista | el sofá a la altura de los ojos sale idéntico byte a byte; las demás no las repetí |
| Solo procesador | APROBADA | `generar.py` no carga torch y pone `CUDA_VISIBLE_DEVICES=-1`; `antes.py` usa el código del catálogo con torch en CPU y 4 hilos; sin Ollama |
| Catálogo sin tocar | APROBADA por método; `git status` BLOQUEADA | solo se leyó; el comando `git status` fue negado por permisos. Importar el código del catálogo puede refrescar `__pycache__`, que git ignora |
| No abrir el trabajo de Astra ni usar la visión local | APROBADA | no se abrieron esos archivos; vi mis dibujos con la herramienta Read |
| Naturalidad con el juez y OpenSketch | NO EJECUTADA | fuera de este encargo |
| ¿Convence? | NO EJECUTADA | lo decide el usuario |

Reproducción: los tres comandos de `RECETA.md`. Tiempos: de 4 a 10 s por vista y menos de 4 minutos todo.
