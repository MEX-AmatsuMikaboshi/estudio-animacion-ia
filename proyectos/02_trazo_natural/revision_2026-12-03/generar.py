"""Reúne las imágenes existentes de T41 a T49 para la revisión del 3 de diciembre."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SALIDA = Path(__file__).resolve().parent
PROYECTO = SALIDA.parent
ANCHO = 1920
MARGEN = 48
CUERPO = ANCHO - 2 * MARGEN
SEPARACION = 32
MITAD = (CUERPO - SEPARACION) // 2
VOLUMEN = "nivel_8_linea_limpia/volumen"
LUGARES = "nivel_9_fondos"
MATERIALES = "nivel_11_materiales"
PESO = "nivel_12_peso_en_movimiento"


def fuente(tamano, negrita=False):
    return ImageFont.truetype("segoeuib.ttf" if negrita else "segoeui.ttf", tamano)


def abrir(ruta):
    with Image.open(PROYECTO / ruta) as original:
        return original.convert("L")


class Lamina:
    def __init__(self, numero, titulo, descripcion):
        self.numero = numero
        self.imagen = Image.new("L", (ANCHO, 3800), 255)
        self.dibujo = ImageDraw.Draw(self.imagen)
        self.texto(MARGEN, 28, "ESCUELA DE TRAZO NATURAL  /  REVISIÓN DEL 3 DE DICIEMBRE", 22, True)
        self.dibujo.text((ANCHO - MARGEN, 28), f"{numero:02d} / 05", anchor="rt", fill=52, font=fuente(22, True))
        self.texto(MARGEN, 64, titulo, 74, True)
        self.texto(MARGEN, 159, descripcion, 29)
        self.y = 227

    def texto(self, x, y, texto, tamano, negrita=False):
        tipo = fuente(tamano, negrita)
        if x + self.dibujo.textlength(texto, font=tipo) > ANCHO - MARGEN:
            raise ValueError(f"El texto rebasa la lámina: {texto}")
        self.dibujo.text((x, y), texto, fill=20 if negrita else 52, font=tipo)

    def foto(self, imagen, x, y, ancho, alto, marco=False):
        escala = min(ancho / imagen.width, alto / imagen.height)
        tamano = (round(imagen.width * escala), round(imagen.height * escala))
        miniatura = imagen.resize(tamano, Image.Resampling.LANCZOS)
        self.imagen.paste(miniatura, (x + (ancho - miniatura.width) // 2, y + (alto - miniatura.height) // 2))
        if marco:
            self.dibujo.rectangle((x, y, x + ancho - 1, y + alto - 1), outline=216, width=2)

    def fila(self, titulo, fotos, alto, rotulos=(), marco=False):
        self.dibujo.line((MARGEN, self.y, ANCHO - MARGEN, self.y), fill=192, width=2)
        self.texto(MARGEN, self.y + 12, titulo, 33, True)
        arriba = self.y + 64
        ancho = (CUERPO - (len(fotos) - 1) * SEPARACION) // len(fotos)
        for i, imagen in enumerate(fotos):
            x = MARGEN + i * (ancho + SEPARACION)
            if rotulos:
                self.texto(x + 12, arriba, rotulos[i], 24, True)
            self.foto(imagen, x, arriba + (41 if rotulos else 0), ancho, alto, marco)
        self.y = arriba + (41 if rotulos else 0) + alto + 34

    def guardar(self, nombre):
        if self.y > self.imagen.height:
            raise ValueError(f"La lámina {nombre} supera el alto disponible.")
        ruta = SALIDA / f"{self.numero:02d}_{nombre}.png"
        self.imagen.crop((0, 0, ANCHO, self.y)).save(ruta, optimize=True)
        print(f"{ruta.name}: {ANCHO} x {self.y} px")


def mitad_de_hoja(imagen, inicio, fin):
    mitad = imagen.width // 2
    return tuple(imagen.crop((x, inicio, x + mitad, fin)) for x in (0, mitad))


def recorte_compartido(fotos):
    cajas = [foto.point(lambda tinta: 255 if tinta < 247 else 0).getbbox() for foto in fotos]
    izquierda = max(0, min(caja[0] for caja in cajas) - 24)
    arriba = max(0, min(caja[1] for caja in cajas) - 18)
    derecha = min(fotos[0].width, max(caja[2] for caja in cajas) + 24)
    abajo = min(fotos[0].height, max(caja[3] for caja in cajas) + 18)
    return tuple(foto.crop((izquierda, arriba, derecha, abajo)) for foto in fotos)


def objetos():
    pagina = Lamina(1, "Taza, grifo y refrigerador", "Tres comparaciones con el mismo encuadre en ambos dibujos.")
    hoja = abrir(f"{VOLUMEN}/antes_y_despues.png")
    titulos = ("Taza de té · borde redondeado", "Grifo · boquilla y base con volumen",
               "Refrigerador abierto · estantes y cajones visibles")
    for i, titulo in enumerate(titulos):
        y = 84 + i * 466
        fotos = recorte_compartido(mitad_de_hoja(hoja, y, y + 415))
        pagina.fila(titulo, fotos, 410, ("Antes", "Después"), marco=True)
    pagina.guardar("objetos")


def lugares():
    pagina = Lamina(2, "Cocina, baño, recámara y calle", "Cocina y baño en dos versiones. Recámara y calle en su primer plano general.")
    for nombre, titulo in (("cocina", "Cocina · nueva línea del grifo y los muebles"), ("bano", "Baño · nueva línea del lavabo y el espacio")):
        hoja = abrir(f"{LUGARES}/{nombre}/linea_v2/antes_y_despues.png")
        fotos = tuple(hoja.crop((628, y, 1248, y + 349)) for y in (34, 442))
        pagina.fila(titulo, fotos, 501, ("Antes · en gris", "Después · línea v2"), marco=True)
    pagina.fila("Recámara y calle · planos generales", (
        abrir(f"{LUGARES}/recamara/recamara.png"), abrir("nivel_10_escenas/calle_balon/calle.png")
    ), 501, ("Recámara · cama y muebles", "Calle · banqueta, bote y balón"), marco=True)
    pagina.guardar("lugares")


def telas_en_lugares():
    pagina = Lamina(3, "La cama y las telas en los lugares", "La cobija cae por los bordes. Luego se añaden una toalla, un mantel y una cortina.")
    cama = abrir(f"{MATERIALES}/cama_antes_y_despues.png")
    fotos = recorte_compartido(mitad_de_hoja(cama, 88, 662))
    pagina.fila("Cama · cobija caída y almohadas apachurradas", fotos, 530, ("Antes", "Después"), marco=True)
    for nombre, titulo in (("bano", "Baño · toalla en la barra"), ("cocina", "Cocina · mantel sobre la mesa"),
                           ("recamara", "Recámara · cortina junto a la cama")):
        hoja = abrir(f"{MATERIALES}/lugares/{nombre}/antes_y_despues.png")
        pagina.fila(titulo, (hoja,), 565)
    pagina.guardar("telas_en_los_lugares")


def materiales():
    pagina = Lamina(4, "Materiales y cinco telas", "Líneas de veta, brillo, costura y pliegue en pruebas del estudio.")
    pagina.fila("Muestrario 1 · madera, metal, vidrio y tapizado", (abrir(f"{MATERIALES}/materiales.png"),), 437)
    hoja = abrir(f"{MATERIALES}/muestrario_2/muestrario_2.png")
    partes = tuple(hoja.crop((24, inicio, 1330, fin)) for inicio, fin in ((99, 1483), (1482, 2866)))
    pagina.fila("Muestrario 2 · cada objeto antes y con líneas de material", partes, 945,
                ("Antes → después", "Antes → después"))
    telas = abrir(f"{MATERIALES}/telas_2/cinco_telas.png")
    pagina.fila("Cinco paños sobre la misma silla", (telas.crop((0, 104, telas.width, telas.height)),), 386)
    pagina.guardar("muestrarios_y_cinco_telas")


def movimiento():
    pagina = Lamina(5, "El peso en movimiento", "Fotogramas de los tres videos. Cada tira se lee de izquierda a derecha, empezando arriba.")
    for nombre, titulo in (("almohada", "Almohada · golpe y rebote en el colchón"),
                           ("libro_y_papel", "Libro y papel · golpe rápido y caída lenta"),
                           ("cortina", "Cortina · dos pulsos de viento")):
        pagina.fila(titulo, (abrir(f"{PESO}/{nombre}/tira.png"),), 576)
    pagina.guardar("peso_en_movimiento")


if __name__ == "__main__":
    objetos()
    lugares()
    telas_en_lugares()
    materiales()
    movimiento()
