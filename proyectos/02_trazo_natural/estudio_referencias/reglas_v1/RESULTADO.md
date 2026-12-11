# T89 · Silla, mesa y taza con una segunda pasada de línea

La lámina pone lado a lado la línea digital v2 y la propuesta. Incluye una ampliación del respaldo para ver el redondeo. La copia privada añade el recorte de estudio correspondiente a cada objeto. [Lámina con dibujos propios](lamina.png) · [Comparación privada](../../../../investigacion/17_referencias_anime/estudios/lamina_propuesta_T89_privada.png)

## Qué cambió al dibujar

- **Silla.** En la ampliación se ve la curva en la esquina superior derecha del respaldo. El canto conserva sus dos líneas y se retiró el tramo corto que llegaba a la punta. El asiento, los postes y las cuatro patas se siguen distinguiendo. [Línea v2](silla_base.png) · [Propuesta](silla_propuesta.png)
- **Mesa.** La diferencia se ve principalmente en el perímetro del tablero. Las líneas interiores conservan la lectura de su espesor y las cuatro patas. [Línea v2](mesa_base.png) · [Propuesta](mesa_propuesta.png)
- **Taza.** La línea interior de la boca baja de peso. El borde exterior y el asa siguen llevando la forma. El fondo queda tapado desde esta vista. [Línea v2](taza_base.png) · [Propuesta](taza_propuesta.png)

## Comprobaciones

| Objeto | Giro y altura de la cámara | Guías entintadas en cada versión | Comparaciones de visibilidad | Desacuerdos |
|---|---:|---:|---:|---:|
| Silla | 25° y 16° | 51 | 14 189 | 0 |
| Mesa | 24° y 23° | 29 | 9 806 | 0 |
| Taza | 24° y 24° | 9 | 8 521 | 0 |

- **APROBADA · Regeneración y revisión visual.** [MEDIDO] Las ocho imágenes son PNG en gris. Abrí las dos láminas. Los tres guiones del catálogo conservaron su huella SHA-256. La misma geometría y cámara alimentan ambas pasadas. En la silla se volvió a pedir el gesto de la mano a partir de las guías modificadas con la misma semilla. [Medidas y parámetros](medidas.json) · [Verificación](verificacion.txt)
- **NO EJECUTADA · Generalización.** Se probaron una cámara por objeto y los pocos casos disponibles en T88. Queda abierta la validez de estas decisiones en otras vistas o muebles, así como la preferencia visual del usuario. [Reglas y confianza](reglas_aprendidas.md)

## Regeneración

Desde la raíz del estudio, con el Python que ya utiliza el catálogo. El comando usa el procesador. Guarda la comparación propia junto a este archivo y la copia de estudio con recortes en su carpeta privada.

```powershell
python -I proyectos/02_trazo_natural/estudio_referencias/reglas_v1/generar.py
```
