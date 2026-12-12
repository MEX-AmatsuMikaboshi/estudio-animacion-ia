# ADR-003 — Pluma programada sobre un modelo con piezas reales

- Estado: ACEPTADA. Decisión técnica de Claude dentro de H-021.
- Fecha: 2026-12-11.

## Contexto

El catálogo dibuja modelos de pocas cajas con la red «mano» o con la tinta digital. Pasa sus exámenes, pero el usuario lo ve cuadrado y poco convincente. Astra entregó cuatro muebles que sí le gustaron, sin usar ni la red ni el director.

## Decisión

Los objetos nuevos se hacen como describe `docs/COMO_DIBUJAMOS.md`. La base técnica es `tinta.py` de `prueba_astra_objetos`: superficies 3D, tapado por profundidad, contorno calculado entre piezas y trazos interiores con entrada y salida finas. Todo en el procesador.

## Consecuencias

- La red «mano» y T11 siguen en pausa; no se borran.
- Los exámenes de medidas bajan de rango: sirven para encontrar errores, no para decir que un dibujo convence.
- Falta pasar la pluma a una herramienta común en `herramientas/` y probarla en movimiento. El grosor del contorno varía según la posición en la pantalla, así que podría ondular al animar [SIN VERIFICAR].
