# Examen del nivel 1 · intento 2 (mano v2)

**FALLIDA la prueba del juez; APROBADAS la naturalidad y la forma.** La mano v2 mejoró mucho en las medidas y a simple vista, pero un juez reentrenado contra ella todavía la reconoce en el 87,5 % de los casos (meta ≤ 60 %).

| Prueba | Meta | Intento 1 (mano v1) | Intento 2 (mano v2) | Estado |
|---|---:|---:|---:|---|
| Aciertos del juez reentrenado (720 dibujos nuevos) | ≤ 60 % | 93,4 % | **87,5 %** (intervalo del 95 %: 85,8–89,1 %) | FALLIDA |
| Naturalidad del movimiento | ≥ 80/100 | 82,6 | **93,3** (personas: 96,1) | APROBADA |
| Error medio de forma | ≤ 5 % | 4,40 % | **1,00 %** (personas: 0,30 %) | APROBADA |
| Lectura a ciegas (24 trazos) | (sin meta) | Codex 16/24 | Claude **14/24** (azar = 12) | — |
| Revisión externa | tras pasar todo | NO EJECUTADA | NO EJECUTADA | — |

[MEDIDO con `examen.py evaluar`, salida en `medicion.json`]. El juez reconoció 593 de 720 personas y 667 de 720 trazos de la mano. 27 trazos de la mano superaron el 5 % de error de forma (antes 42); el peor fue un zigzag con 58 % ([ver `medicion.json`]). El trazo más largo tuvo 560 puntos (en el intento 1 hubo uno de 19 347).

## Qué cambió (la mano v2)

`herramientas/trazo_mano_v2.py`. Misma red que la v1 (`nivel_1_mano/mano.pt`), sin reentrenar. Dos cambios [DECISIÓN DE DISEÑO]:

1. **Ritmo de entrada y salida humano.** Para cada guía se escoge un trazo humano **de entrenamiento** con guía de largo parecido (uno al azar entre los 40 más parecidos) y se copian sus intervalos de tiempo en orden: el primero (la pantalla tarda en registrar el segundo punto, ~54 ms), los de en medio y, al levantar la pluma, el último (la persona se queda quieta un momento, ~33 ms). En la v1 el primero y el último duraban ~15 ms, como los de en medio.
2. **Freno de seguridad.** Si el trazo lleva 3 veces los puntos de su plantilla (+20), la pluma se levanta.

Primero se comparó contra la v1 en las 480 guías de **validación** del intento 1, con el juez del intento 1: llamó humanos a 23 trazos de la v1 y a **246** de la v2; el error de forma bajó de 1,28 % a 0,80 % ([`comparar_v1.json`](comparar_v1.json)). Con eso se abrió este examen con dibujos nuevos: se excluyeron los 3 800 del intento 1 y todos los que T05 usó.

## Qué delata todavía a la mano (diagnóstico en validación)

- **Ya no es el tiempo.** Con el juez de este intento, dar a la mano los intervalos exactos de la persona solo hace pasar por humanos 87 de 480 trazos (sin cambio: 30); estirarla a la misma duración, 33. [MEDIDO, [`diagnostico.json`](diagnostico.json)]
- **Es el camino, punto a punto.** La mano cambia de dirección entre pasos seguidos más que la persona (giro mediano 0,142 contra 0,095 radianes) y da el doble de pasitos cortos (12 % contra 6 %), repartidos a lo largo de todo el trazo. [MEDIDO, [`donde_mira.json`](donde_mira.json)]
- **Bajar la "temperatura" del sorteo no lo arregla.** A 0,5 el giro baja solo a 0,111 y la naturalidad cae a 86,4. [MEDIDO, [`temperatura.json`](temperatura.json)]
- **Hipótesis para el intento 3:** al preparar los datos de la v1, cada punto humano se movió al azar ±0,5 píxel para borrar los escalones de la pantalla, y la red lo aprendió como temblor. Comprobación parcial: con ese mismo ruido, el giro de trazos humanos sube de 0,095 a 0,124 (explica más o menos la mitad de la diferencia), pero no explica los pasitos cortos, y el juez sigue llamando humanos a 341 de esos 480 trazos. [MEDIDO, [`hipotesis_ruido.json`](hipotesis_ruido.json)] Es una pista, no una prueba.

## Qué se ve a simple vista

Abre primero [la hoja a ciegas](hoja_a_ciegas.png) (4 filas de 6; punto verde = inicio; rojo = tramos rápidos) y después [la rotulada](hoja_rotulada.png). Claude acertó 14 de 24 antes de ver la clave ([`lectura_ciega.txt`](lectura_ciega.txt)): a ojo, ya casi no se distinguen.

## Cómo reproducir

Desde la raíz del estudio, cada comando por separado:

```
python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/comparar_v1.py
python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/gpu_preparar.csv -- python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/preparar.py
python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/gpu_juez.csv -- python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/examen.py entrenar
python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/examen.py evaluar
python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/diagnostico.py
python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/donde_mira.py
python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/temperatura.py
python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/hipotesis_ruido.py
```

La receta del juez es la misma del intento 1 (`examen.py` es una copia sin cambios: misma red, 16 épocas, la mejor en validación, umbral 0,5). Pruebas técnicas: preparación, entrenamiento del juez (116 s, máx. 57 °C, 108 W), evaluación y hojas APROBADAS. El proceso del juez volvió a salir con el código 0xC0000409 **después** de guardar (igual que en el intento 1; causa [SIN VERIFICAR]); el modelo guardado carga bien.

Datos: Google Creative Lab, *The Quick, Draw! Dataset*, raw, CC BY 4.0, https://github.com/googlecreativelab/quickdraw-dataset
