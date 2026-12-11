# Cepillo de dientes de dos filas

[DECISIÓN DE DISEÑO] Modelo sencillo de mango, cuello, cabezal y doce cerdas, basado en el ejercicio de contacto de T32. La escala y la separación de las cerdas dejan leer la flexión en el dibujo. [Prueba de contacto](../../nivel_5_movimiento/interacciones/RESULTADO.md).

| Parte | Dimensión del guion |
|---|---|
| Cuerpo rígido | 158,3 mm de extremo a extremo. |
| Cabezal | 20,4 mm de ancho máximo. |
| Cerdas | 12 en dos filas, de 16,3 a 17,3 mm de largo y 0,5 mm de diámetro. |

Como referencia de producto, Curaden declara un cabezal compacto, 5 460 filamentos y 0,1 mm de diámetro por filamento para su CS 5460. Las otras medidas del guion corresponden al modelo del estudio. [Ficha del fabricante](https://curaprox.com/info/toothbrushes/cs-5460).

## Orden de construcción

1. Unir las secciones del mango, el cuello y el cabezal. Cada renglón del perfil fija posición, altura central, semiespesor y semiancho.
2. Asentar las raíces en la cara inferior del cabezal. Cada cerda tiene su propio largo y conserva su raíz al girar la cámara.
3. Proyectar el cuerpo y las cerdas rectas. Recortar con la profundidad del cuerpo y pasar los contornos visibles a la mano v6.

Desde la raíz del estudio, con el guion en milímetros:

```powershell
python -B -I proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/cepillo/guion.json
```
