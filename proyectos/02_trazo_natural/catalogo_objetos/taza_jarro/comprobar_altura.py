"""Comprueba cuándo se alcanza a ver el centro del fondo del jarro."""
import json
from pathlib import Path
import sys

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from taza.generar import CarasProyectadas, Rayos, Taza, np, v


def main():
    guion = json.loads((AQUI / "guion.json").read_text(encoding="utf-8"))
    jarro = Taza.desde_guion(guion)
    mallas = jarro.mallas()
    vertices = np.vstack([m.vertices for m in mallas])
    triangulos = np.concatenate([m.triangulos for m in mallas])
    centro = np.array([[0, jarro.fondo, 0]])
    camara = guion["camara"]
    resultados = {}
    for altura in (0, 59, 69, camara["alturas_hoja"][-1]):
        giros = []
        for paso in range(8):
            giro = camara["giro_inicial"] + 45 * paso
            vista = v.Vista(vertices, giro, altura)
            rayo = bool(Rayos(triangulos, vista.ojo).libres(centro)[0])
            pantalla = bool(CarasProyectadas(triangulos, vista).libres(centro)[0])
            giros.append(dict(giro=giro, rayo=rayo, pantalla=pantalla))
        resultados[altura] = dict(giros=giros, visible=sum(f["rayo"] for f in giros),
                                  desacuerdos=sum(f["rayo"] != f["pantalla"] for f in giros))
    v.guardar(AQUI / "examen_altura.json", resultados)
    for altura, fila in resultados.items():
        print(f"{altura} grados: {fila['visible']}/8 visibles, {fila['desacuerdos']} desacuerdos.")


if __name__ == "__main__":
    main()
