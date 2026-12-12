# Revisión del director (2026-12-11)

Escrita por Claude desde el chat, después de ver las imágenes y compararlas con `prueba_astra_objetos`.

## Veredicto

Mejora lo que había en el catálogo, pero **queda por debajo de Astra**. La última palabra es del usuario.

| | Astra (encargo 32) | Claude (encargo 34) |
|---|---|---|
| Tiempo | 25 min | 35 min (el informe dice "unas 3 horas"; el registro marca 2 121 s) |
| Armado de las piezas | Muy claro | Claro en la estufa y las mesas |
| Telas y peso | Cuelgan y se hunden | Los cojines parecen paneles; el peso casi no se nota de frente |
| Línea | Continua, con entradas y salidas finas | **Se corta en guiones** en los cojines y en el hueco del asiento |
| Vida | Lista del mandado, lentes, libros | Taza, control, comal, trapo: más genérico |
| Cuarto | Se siente habitado | Vacío; a la mesa de centro se le desvanecen las patas sobre el tapete |

## Comprobado aquí

- Repetición: APROBADA. `generar.py` dio 52 imágenes idénticas de 52, en 4 min 6 s.
- Catálogo y demás carpetas sin cambios: APROBADA.
- `CRITERIO.md` se escribió después del primer sofá, no antes. Es una diferencia de método con Astra.

## Por qué quedó abajo, según lo que se ve

1. La línea se decide punto por punto según si se ve o no, y en zonas de contacto parpadea. Astra saca el contorno de qué pieza está adelante, y por eso no se corta.
2. Los cojines son cajas infladas. A las almohadas de Astra les sobra tela y tienen puntas caídas.
3. Se paró en lo correcto. Las notas finales enumeran fallas visibles que no se corrigieron.
