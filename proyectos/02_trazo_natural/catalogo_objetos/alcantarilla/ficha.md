# Tapa circular de alcantarilla con marco y relieve

- **Medidas de referencia.** La ficha CBHY70SF publica 600 mm de abertura libre, 660 mm de diámetro de tapa, 705 mm de diámetro exterior del conjunto y 60 mm de altura. [Saint-Gobain PAM, ficha MB12MCNHAC449, p. 1](https://www.pamline.com/media/24276/download?inline=#page=1).
- **[DECISIÓN DE DISEÑO]** El marco del dibujo tiene un escalón interior donde descansa el disco. Ocho barras radiales sobresalen 6 mm del disco. Esta altura y distribución son elecciones del dibujo [SIN VERIFICAR] [DATO NO VERIFICADO] para un producto real.
- **Construcción.** Levantar el anillo exterior, formar el escalón interior, sentar el disco y montar las barras radiales con un aro central. Las barras tienen altura en el modelo 3D.

La cámara gira a 14° y a 64°. La hoja incluye una fila inferior a −22° que permite ver qué queda tapado por el disco y el marco. [Examen](RESULTADO.md) · [Datos por vista](examen.json).

```powershell
python -B -I proyectos/02_trazo_natural/catalogo_objetos/generar.py proyectos/02_trazo_natural/catalogo_objetos/alcantarilla/guion.json
```
