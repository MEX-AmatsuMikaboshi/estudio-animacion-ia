"""Compara la selección a ciegas de Codex con la clave de la hoja T06."""
import json
from pathlib import Path

carpeta = Path(__file__).resolve().parent
# Posiciones elegidas antes de ver la clave. Se lee de izquierda a derecha por fila.
seleccion_mano = {1, 3, 4, 7, 8, 12, 13, 16, 18, 19, 21, 24}
clave = json.loads((carpeta / "clave.json").read_text(encoding="utf8"))
aciertos = sum((int(k) in seleccion_mano) == (v["origen"] == "mano") for k, v in clave.items())
print(f"Codex identificó {aciertos}/{len(clave)} orígenes en esta hoja.")
