# T17 · Cilindro, cono y pirámide

**Examen FALLIDO en el juez.** Forma, perspectiva y naturalidad pasaron sus pruebas. T17 queda en `[!]` tras la ronda indicada por el director. La siguiente tarea es T18.

Se dibujaron 36 vistas de examen con la mano v15 c3, cuatro por sólido y por altura de cámara. La hoja de muestra mantiene las proporciones y el tamaño de cada figura al cambiar la vista. Los tres GIF muestran la vuelta completa sobre un eje inclinado, desde una cámara fija. Los bordes tapados aparecen como líneas de construcción claras y delgadas.

- [Hoja de los tres sólidos desde arriba, a media altura y desde abajo](hoja_vistas.png)
- [Cilindro girando](cilindro_girando.gif) · [tira de nueve cuadros](tira_cilindro.png)
- [Cono girando](cono_girando.gif) · [tira de nueve cuadros](tira_cono.png)
- [Pirámide girando](piramide_girando.gif) · [tira de nueve cuadros](tira_piramide.png)

## Examen

Los umbrales se fijaron en [criterio.md](criterio.md) antes de dibujar. Las cifras de resultados son [MEDIDO].

| Prueba | Resultado | Estado |
|---|---|---|
| 1. Forma | Error medio de 0,39 % y máximo de 0,48 %, frente a los topes de 2 % y 5 %. Se dibujaron todas las líneas previstas. | APROBADA |
| 2. Perspectiva | Error medio de 0,32° en 180 rectas. 60/60 fugas y 36/36 elipses dentro de 5°. Los tres sólidos alcanzaron el criterio. | APROBADA |
| 3. Naturalidad | 86,2/100 frente al mínimo de 80. Los diseñadores reservados para el control obtuvieron 85,9/100 con la misma medida. | APROBADA |
| 4. Juez reentrenado | 84,2 % de exactitud equilibrada tras cuatro épocas, frente al máximo de 60 %. Identificó el 79,7 % de los trazos humanos y el 88,7 % de los trazos de la mano. | FALLIDA |
| 5. Hoja a ciegas y revisión externa | Codex distinguió 20/24 recortes. La revisión externa requería pasar el examen automático. | Revisión externa NO EJECUTADA |

### Qué muestran las imágenes

En el cilindro se ve el borde completo de la tapa que mira a la cámara. En el cono, al pasar a una vista baja, se distingue la base firme. En la pirámide el contorno se mantiene más oscuro que las diagonales y aristas traseras. Algunos repasos se juntan y dejan tramos más gruesos. En varios cuadros de la pirámide se ven líneas de construcción que sobresalen de la base y pequeños sobrepasos en la punta. La forma de algunos recortes permitía intuir de qué grupo venían en la hoja a ciegas.

La comprobación por rayos de aristas y elipses dio un desacuerdo en 17 420 puntos, en la base del cono de la vista 17. Los 50 trazos ocultos del examen se dibujaron antes del contorno y su grosor nominal fue como máximo el 56 % del trazo visible más delgado de su dibujo. El mayor error de abertura fue de 1,47° en la tapa de un cilindro.

Se abrieron la hoja, las tiras y las dos hojas de recortes. Se leyeron los 48 cuadros distintos de cada GIF [MEDIDO]. La red dibujó 1 968 de 1 971 trazos del examen y 7 224 de 7 240 en los GIF. En los restantes actuó el respaldo que sigue la guía cuando la red se desvía o el trazo es demasiado corto.

### Cómo se hizo y cómo repetirlo

Se reutilizó la geometría de `herramientas/trazo_espacio3d.py` y el planeador v2. En la prueba de desarrollo se veían huecos en algunas uniones de los cilindros y cruces largos en las puntas. Acoté el sobrepaso de las guías rectas a lo largo de cada borde [DECISIÓN DE DISEÑO]. La red conserva el movimiento lateral. Las guías largas que quedaron en el respaldo se ofrecieron por tramos a la misma red, como en el segundo intento de la pelota. Todo se ejecutó en CPU.

La primera hoja con escala fija mostró un error de orientación de la cámara. Corregí el signo de la inclinación al proyectar, añadí una comprobación de que la cámara apunta al centro y regeneré las vistas y el examen. La primera corrida del juez se interrumpió durante el entrenamiento. El juez de la tabla se entrenó con la proyección corregida.

Desde esta carpeta, cada comando regenera sus archivos.

```powershell
python -I -B ../../nivel_2_figuras/cpu.py correr.py desarrollo
python -I -B ../../nivel_2_figuras/cpu.py correr.py examen
python -I -B ../../nivel_2_figuras/cpu.py correr.py vistas
python -I -B ../../nivel_2_figuras/cpu.py correr.py giros
python -I -B ../../nivel_2_figuras/cpu.py juez_solidos.py
python -I -B verificar.py
```

- Forma, perspectiva, rayos y naturalidad medida por vista y por sólido en [examen.json](examen.json). Dibujos en [hoja_examen.png](hoja_examen.png).
- Entrenamiento del juez con 13 756 trazos humanos y 5 606 de la mano. Prueba con 25 112 trazos humanos y 1 971 de la mano. Medidas y evolución por época en [juez_cpu.json](juez_cpu.json).
- [Hoja a ciegas](hoja_a_ciegas.png), [hoja rotulada](hoja_rotulada.png), [apuesta de Codex](apuesta_codex.json) y [clave](clave.json). Comparación interna con [OpenSketch](../../datos/opensketch/LEEME.md). Licencia [SIN VERIFICAR].
- Cuadros y proporción de trazos dibujados por la red en [giros.json](giros.json) y [verificacion.json](verificacion.json).
