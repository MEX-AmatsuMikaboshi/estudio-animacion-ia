# Receta 8 · Cuando una línea se pone de canto

[DECISIÓN DE DISEÑO] Encuadra la vuelta entera una sola vez. Mantén fijos el centro, el radio y el aumento.
Para una marca interior, suelta la presión al girar la cara hasta el perfil. Conserva la silueta. En [la pluma](tinta.py) el grosor se multiplica por `u²(3 − 2u)`, con `u` igual al coseno entre la normal y la dirección al ojo, dividido entre 0.36 y limitado a 0–1.
Mira 12 cuadros separados 5° y compara el mismo giro antes y después. Cuenta los saltos del trazo aparte de la tinta total, que también cambia cuando una pieza tapa a otra.
[CÁLCULO] En [estas pruebas](prueba_giro/medidas.json) los saltos de más de medio grosor previsto bajaron de 36 a 0 en la licuadora y de 66 a 0 en el microondas.
