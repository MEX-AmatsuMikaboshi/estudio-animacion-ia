# T27 · Qué debe cumplir la pelota que rebota

Fijado el 1 de diciembre de 2026, antes de dibujar. Todas las pruebas de abajo quedan **NO EJECUTADAS** en esta vuelta. [Investigación y fuentes](../../../../investigacion/14_trazo_natural/movimiento/como_se_anima.md).

## Plano común de A y B

[DECISIÓN DE DISEÑO] Se usa el director v4 y la mano v15 c3 del nivel 4. La pelota lleva una marca asimétrica sobre su superficie. A conserva la esfera y B se deforma. El suelo, la semilla, el avance horizontal y el giro de la marca se comparten entre A y B. Se hacen ambas versiones desde una cámara fija de perfil y luego se repiten con una cámara en órbita. Los pares A/B usan el mismo encuadre y cámara en cada dibujo. La cámara apunta a un punto fijo de la escena para que el recorrido se vea sobre el piso. Se parte de una elevación de 12° y una distancia de doce diámetros al centro de la escena. La órbita conserva ambas y completa una vuelta entre los dibujos inicial y final.

[DECISIÓN DE DISEÑO] Se exporta a 24 cuadros por segundo, en dos. Los cuadros de video numerados desde cero van de 0 a 71. Cada par usa la misma imagen, incluida la perspectiva de la cámara. Hay 36 dibujos de base por variante y cámara. La hoja de espaciado muestra sus posiciones superpuestas en vista de perfil, con los impactos y las cimas indicados.

## Trayectoria y golpe

[DECISIÓN DE DISEÑO] La unidad es el diámetro original `D`, con radio `R = D/2`. La gravedad del ejercicio vale `g = 4D/s²` y el avance horizontal `u = 1,5D/s`. La pelota cae desde reposo vertical, con avance horizontal. La marca da un giro de `u·t/R` radianes alrededor del eje horizontal perpendicular al avance. Se aplica ese giro a la pelota antes de deformarla.

[CÁLCULO] El cuadro de dibujo par `n` representa `t = n/24` segundos. La altura `h` es la distancia entre el punto más bajo de la pelota y el piso. Antes del primer golpe, `h = g·(t₁² − t²)/2`, con `t₁ = 14/24 s`. Cada salto parte y vuelve al piso. Si su duración es `T` y han pasado `τ` segundos desde el golpe, `h = g·τ·(T − τ)/2` y la altura máxima es `g·T²/8`. La velocidad vertical de salida es `g·T/2`. Las duraciones elegidas producen salidas más lentas en cada rebote y colocan los contactos en cuadros pares.

| Tramo | Cuadros de video | Altura máxima desde el borde inferior [CÁLCULO] |
|---|---:|---:|
| Caída inicial | 0–14 | `49/72 D` |
| Primer rebote | 14–38 | `1/2 D` |
| Segundo rebote | 38–56 | `9/32 D` |
| Tercer rebote | 56–70 | `49/288 D` |

[DECISIÓN DE DISEÑO] En B el factor vertical `s` vale `0,92` en los cuatro contactos y `1,08` un dibujo antes y después de cada contacto que tenga vecino. En los demás dibujos vale `1`. En A vale `1` todo el tiempo. [CÁLCULO] Las escalas horizontales son `1/√s` en los dos ejes y, con el centro a `h + R·s`, el punto inferior queda a `h` del piso. El producto de las tres escalas es `1`, así que el volumen de la pelota original se conserva.

## Examen

- **Trayectoria y forma.** Por cada dibujo, registrar las coordenadas del centro que usó el director. Compararlas con una referencia que calcule `x = x₀ + u·t` y `y = h + R·s` sin usar las posiciones guardadas por el director. Error máximo de centro **≤ 2 % de D**. Registrar también el error medio del contorno dibujado a su guía en cada cuadro.
- **Deformación.** Comprobar el volumen a partir de los tres radios realmente usados, con tolerancia numérica relativa `10⁻⁹`. Medir el área de la silueta proyectada, con una comprobación independiente de la mano y de la guía base. Comparar B con A en el mismo cuadro y cámara. El área puede cambiar **≤ 5 %** aun en el cuadro más distinto. El control de área en pantalla complementa la conservación del volumen 3D.
- **Contacto y cadencia.** Los cuatro dibujos de contacto son `14`, `38`, `56` y `70`, cada uno repetido en el cuadro siguiente. En los demás dibujos debe haber separación positiva. Medir la distancia mínima al piso con los radios y el centro, con tolerancia numérica `10⁻⁹ D`, y mirar la tinta alrededor de los cuatro golpes para detectar un cruce aparente. Verificar que cada MP4 tiene 72 cuadros a 24 fps y que sus cuadros fuente se mantienen por parejas.
- **Visibilidad.** Conservar la marca en coordenadas de la pelota. Comparar el recorte con un programa aparte que calcule qué encuentra primero un rayo de cámara al probar contra la pelota deformada y el suelo. Anotar el número de muestras, los desacuerdos y cuándo queda visible al menos un fragmento. Exigir **cero desacuerdos** en las muestras, repartidas por toda la marca y sus cruces por el borde.
- **Naturalidad.** Medir y reportar el juez, con exactitud y número de ejemplos humanos y dibujados por la mano. Reusar la comparación con contornos humanos de OpenSketch del nivel 4 y registrar el reparto de prueba. Reportar también la medida de naturalidad del movimiento y lo que se ve en la hoja. El juez queda como diagnóstico en T27 por decisión del director. [Resultado del juez anterior](../../nivel_4_3d/solidos/RESULTADO.md).

[DECISIÓN DE DISEÑO] Al terminar la producción, quedan cuatro MP4 (A y B × cámara fija y en órbita), `hoja_espaciado.png` y `RESULTADO.md` con las comprobaciones de cada uno. Los dibujos se harán a partir de este criterio en la próxima vuelta.
