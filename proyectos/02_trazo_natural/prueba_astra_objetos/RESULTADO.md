# Cuatro objetos de la casa (encargo 32)

Los dibujos, la receta y la revisión son de GPT-6.3 Astra en xhigh (2026-12-11). **Este informe lo escribió Claude**, porque a Astra se le acabó la cuota de Codex a las 18:27, antes de escribirlo.

Abre primero [lamina_antes_despues.png](lamina_antes_despues.png) y después [recamara.png](recamara.png).

## Qué cambió

- **Cama:** la cobija cuelga y se junta en las esquinas, las almohadas ceden y la cabecera está armada por piezas.
- **Buró:** tiene postes, cubierta, cajón con jaladera y repisa con libros.
- **Silla:** el respaldo es curvo, con listones, y el asiento está acolchado.
- **Refrigerador:** las puertas tienen grosor, empaque, bisagra y jaladeras de verdad; hay una lista del mandado con «pan» tachado.

## Qué sigue sin convencer, según Claude

- La línea todavía es muy pareja y limpia. Se nota más en el refrigerador, que sigue siendo una caja recta.
- En la recámara, el amarre de la cortina parece un bloque duro y la cortina termina cortada.
- El tinaco de la ventana se confunde con un jarrón flotando.
- La esquina izquierda de la cobija termina en un pico roto.
- Los lentes del buró se ven enredados en algunas vistas.

## Comprobaciones

| Prueba | Resultado |
|---|---|
| Cuatro objetos, tres vistas cada uno, mismo modelo en las tres | APROBADA (comprobador de `generar.py`) |
| Repetir los dibujos desde cero | APROBADA: Claude corrió `generar.py`; 42 imágenes idénticas, 0 distintas, en 1 min 54 s |
| No tocar el catálogo ni otras carpetas | APROBADA: sin cambios fuera de esta carpeta |
| Objetos en movimiento | NO EJECUTADA |
| Opinión del usuario | NO EJECUTADA |

## Repetir

```powershell
python -I -B proyectos/02_trazo_natural/prueba_astra_objetos/generar.py
```

Las fuentes están en [CRITERIO.md](CRITERIO.md), la receta en [RECETA.md](RECETA.md) y las correcciones en [REVISION.md](REVISION.md).
