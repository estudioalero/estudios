# La fachada: un hotel de noche donde cada ventana es un enlace medido. Se dibuja solo a partir de los totales.
import io, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

TINTA, PAPEL, ROSA, GRIS = "#0c0c0e", "#f3efe8", "#ff2d55", "#a5a19a"

def en_columnas(n):
    """Columnas del edificio: si se puede, las que llenan todos los pisos justo."""
    justas = [n // f for f in range(1, n + 1) if n % f == 0 and 1.8 <= n / f / f <= 3.2]
    return min(justas, key=lambda c: abs(c * c / n - 2.14)) if justas else max(1, round(math.sqrt(n * 15 / 7)))

def reparte(casos, columnas):
    """Decide dónde va cada ventana: al azar, con los casinos lejos entre sí. El lugar no significa nada."""
    n = sum(casos.values()); filas = math.ceil(n / columnas); arriba = n - columnas * (filas - 1)
    # Si no calza justo, el piso de arriba queda más angosto y centrado
    lugares = [(c + (columnas - arriba) / 2, 0) for c in range(arriba)] + [(c, f) for f in range(1, filas) for c in range(columnas)]
    raro = [k for k, v in casos.items() for _ in range(v) if k not in ("llega", "no abre")]
    for intento in range(5000):
        azar = random.Random(intento); sitio = lugares[:]; azar.shuffle(sitio)
        puesto = list(zip(sitio, raro))
        lejos = lambda a, b, d: math.dist((a[0], a[1] * 1.4), (b[0], b[1] * 1.4)) >= d
        casinos = [p for p, k in puesto if k == "casino"]
        minimo = columnas / max(3, len(casinos)) * 1.05
        if all(lejos(a, b, minimo) for i, a in enumerate(casinos) for b in casinos[:i]) and \
           all(lejos(a, b, 1.9) for i, (a, _) in enumerate(puesto) for b, _ in puesto[:i]) and \
           all(0 < x < columnas - 1 for x, _ in casinos):
            break
    resto = ["llega"] * casos["llega"] + ["no abre"] * casos["no abre"]
    azar.shuffle(resto)
    return puesto + list(zip(sitio[len(raro):], resto)), filas

class Lienzo:
    """Dibuja en medidas lógicas y al doble de tamaño, para que los bordes salgan limpios."""
    def __init__(self, ancho, alto, escala, letras):
        self.e = escala * 2; self.tam = (round(ancho * self.e), round(alto * self.e)); self.letras = letras
        self.final = (round(ancho * escala), round(alto * escala))
        self.img = Image.new("RGB", self.tam, TINTA); self.luz = Image.new("RGB", self.tam); self.neon = Image.new("RGB", self.tam)
        self.d, self.dl, self.dn = map(ImageDraw.Draw, (self.img, self.luz, self.neon))
    def p(self, *v): return [round(x * self.e) for x in v]
    def caja(self, x, y, w, h, color, d=None, radio=0): (d or self.d).rounded_rectangle(self.p(x, y, x + w, y + h), radio * self.e, fill=color)
    def linea(self, pts, color, grosor, d=None):
        (d or self.d).line([tuple(self.p(*q)) for q in pts], fill=color, width=max(1, round(grosor * self.e)), joint="curve")
    def fuente(self, cual, cuerpo): return ImageFont.truetype(io.BytesIO(self.letras[cual]), round(cuerpo * self.e))
    def ancho(self, t, cual, cuerpo, aire=0): return self.fuente(cual, cuerpo).getlength(t) / self.e + aire * cuerpo * (len(t) - 1)
    def texto(self, x, y, t, cual, cuerpo, color, ancla="l", aire=0, d=None):
        """y es la línea base; ancla l, m o r; aire es la separación entre letras."""
        f = self.fuente(cual, cuerpo); w = self.ancho(t, cual, cuerpo, aire); x -= {"l": 0, "m": w / 2, "r": w}[ancla]
        for i, s in enumerate(t):
            (d or self.d).text((x * self.e + f.getlength(t[:i]) + i * aire * cuerpo * self.e, y * self.e), s, font=f, fill=color, anchor="ls")
    def degradado(self, x, y, w, h, arriba, abajo):
        a, b, c, e = self.p(x, y, x + w, y + h)
        tira = Image.linear_gradient("L").resize((c - a, e - b))
        self.img.paste(Image.composite(Image.new("RGB", tira.size, abajo), Image.new("RGB", tira.size, arriba), tira), (a, b))
    def suma(self, capa, radio, fuerza):
        chica = capa.resize((self.tam[0] // 4, self.tam[1] // 4)).filter(ImageFilter.GaussianBlur(radio * self.e / 4)).resize(self.tam, Image.BICUBIC)
        self.img = ImageChops.add(self.img, chica.point(lambda v: min(255, int(v * fuerza))))
        self.d = ImageDraw.Draw(self.img)

def ventana(L, x, y, w, h, clase, azar):
    m = w * .09
    L.caja(x - m, y - m, w + 2 * m, h + 2 * m, "#09090b")                      # hueco
    L.caja(x - 1.9 * m, y + h + m, w + 3.8 * m, m * 1.1, "#45454e")           # alféizar
    if clase == "llega":
        L.degradado(x, y, w, h, "#fff0d6", "#f0cf97")
        tela = "#d2ac74"; forma = azar.randrange(5)                          # cortinas: solo variedad, no son dato
        if forma == 0: L.caja(x, y, w * .22, h, tela); L.caja(x + w * .78, y, w * .22, h, tela)
        if forma == 1: L.caja(x, y, w, h * .3, tela)
        if forma == 2: L.caja(x, y, w * .3, h, tela)
        if forma == 3: L.caja(x + w * .7, y, w * .3, h, tela)
        L.caja(x + w / 2 - m * .35, y, m * .7, h, "#5b4c30")
        L.caja(x, y, w, h, "#ffc477", L.dl)
    elif clase == "casino":
        L.caja(x, y, w, h, "#3d0716"); r = w * .1
        for d, color in ((L.dn, ROSA),):
            d.rounded_rectangle(L.p(x, y, x + w, y + h), fill=color, radius=r * L.e)
        L.d.rounded_rectangle(L.p(x + r, y + r, x + w - r, y + h - r), w * .12 * L.e, outline="#ff6d88", width=round(w * .085 * L.e))
        c = min(h * .66, w * .98); L.texto(x + w / 2, y + h / 2 + c * .36, "7", "AleroAncha", c, "#ffd3db", "m")
    else:
        L.degradado(x, y, w, h, "#141418", "#0b0b0d")
        L.caja(x + w / 2 - m * .35, y, m * .7, h, "#2b2b32")
        if clase == "en venta":
            L.caja(x - w * .06, y + h * .3, w * 1.12, h * .38, "#8d8a84")
            if w * L.e > 44: L.texto(x + w / 2, y + h * .49 + w * .11, "VENTA", "AleroFuerte", w * .3, TINTA, "m")
        if clase == "ajena": L.texto(x + w / 2, y + h / 2 + w * .36, "?", "AleroAncha", w, "#a5a19a", "m")
        if clase == "vacía":
            for a, b in (((x, y), (x + w, y + h)), ((x + w, y), (x, y + h))): L.linea([a, b], "#8d8a84", w * .09)

def edificio(L, x, y, ancho, casos, prop=.59, letrero=True, base=True):
    """Dibuja letrero y fachada. (x, y) es la esquina de arriba del letrero. Devuelve dónde toca el suelo."""
    columnas = en_columnas(sum(casos.values())); puestos, filas = reparte(casos, columnas); azar = random.Random(7)
    borde = ancho * .035; paso = (ancho - 2 * borde) / columnas; alto = ancho * prop / filas; w = paso * .62; h = min(alto * .68, w * 2)
    if letrero:
        n = sum(casos.values()); pct = f"{round(100 * (n - casos['llega']) / n)}"; c = ancho * .218
        frase = ["de los enlaces", "no llega"]; k = c * .29
        a1 = L.ancho(pct, "AleroAncha", c, -.015); a2 = L.ancho("%", "AleroAncha", c * .62, 0); hueco = c * .12
        a3 = max(L.ancho(t, "AleroFuerte", k, -.015) for t in frase); total = a1 + a2 + 2.6 * hueco + a3
        x0 = x + (ancho - total) / 2; pie = y + c * .74
        for i in range(10):                                                   # andamio del letrero
            q = x + ancho * (.03 + .94 * i / 9); L.linea([(q, pie + c * .06), (q, pie + c * .34)], "#4b4b55", 1.8)
            if i < 9: L.linea([(q, pie + c * .34), (q + ancho * .94 / 9, pie + c * .06)], "#36363e", 1.2)
        L.linea([(x + ancho * .01, pie + c * .085), (x + ancho * .99, pie + c * .085)], "#5d5d68", 2.6)
        for d, col in ((L.d, PAPEL), (L.dl, "#7a6544")):
            L.texto(x0, pie, pct, "AleroAncha", c, col, aire=-.015, d=d)
            L.texto(x0 + a1 + hueco * .7, pie, "%", "AleroAncha", c * .62, col, d=d)
            for i, t in enumerate(frase): L.texto(x0 + a1 + a2 + 2.6 * hueco, pie - c * .02 - (1 - i) * k * 1.12, t, "AleroFuerte", k, col, aire=-.015, d=d)
        y = pie + c * .34
    alero = ancho * .018; L.caja(x - alero * 1.6, y, ancho + alero * 3.2, alero, "#3b3b43"); y += alero   # el alero
    cuerpo = filas * alto + borde * 1.1
    L.degradado(x, y, ancho, cuerpo, "#2d2d34", "#1f1f25")
    for f in range(1, filas): L.caja(x, y + borde * .55 + f * alto - 1.2, ancho, 1.6, "#3a3a43")
    ys = y + borde * .55 + (alto - h) * .45
    for (c, f), clase in sorted(puestos): ventana(L, x + borde + c * paso + (paso - w) / 2, ys + f * alto, w, h, clase, azar)
    y += cuerpo
    if base:                                                                 # entrada
        z = ancho * .062; L.caja(x - alero, y, ancho + 2 * alero, z * .2, "#3b3b43"); L.caja(x, y + z * .2, ancho, z * .8, "#121215")
        L.caja(x + ancho / 2 - z * 2, y + z * .2, z * 4, z * .13, "#5d5d68")
        for s in (-1, 1): L.degradado(x + ancho / 2 + (s - 1) * z * .5 + s * 1.5, y + z * .38, z, z * .62, "#3a3a43", "#2a2a31")
        y += z
        L.caja(x - ancho * .09, y, ancho * 1.18, 2.4, "#4a4a53")
    return y

def muestrita(L, x, y, w, clases):
    for i, c in enumerate(clases): ventana(L, x + i * w * 1.75, y, w, w * 1.5, c, random.Random(4))

def dato(L, x, y, k, clases, numero, lineas, cuerpo=31):
    """Una clave de lectura: ventana de muestra, número y qué significa."""
    muestrita(L, x + 4, y - 46 * k, 31 * k, clases)
    L.texto(x + 54 * k, y, str(numero), "AleroAncha", 64 * k, PAPEL, aire=-.01)
    for i, t in enumerate(lineas): L.texto(x, y + (44 + i * 36) * k, t, "AleroTexto", cuerpo * k, PAPEL if i == 0 else GRIS)

def grande(L, x, y, numero, palabra, clase):
    """La misma clave en grande y centrada en x, para tamaños chicos."""
    k = min(1, 310 / (L.ancho(str(numero), "AleroAncha", 130, -.01) + 92)); a = L.ancho(str(numero), "AleroAncha", 130 * k, -.01)
    w = 62 * k; x0 = x - (a + w * 1.48) / 2
    ventana(L, x0, y - 94 * k, w, 94 * k, clase, random.Random(4)); L.texto(x0 + w * 1.48, y, str(numero), "AleroAncha", 130 * k, PAPEL, aire=-.01)
    L.texto(x, y + 68, palabra, "AleroFuerte", 56, PAPEL, "m")

def fachada(casos, letras, formato="horizontal", escala=1.0, pie=None, alto=800):
    """casos = {"llega", "no abre", "en venta", "vacía", "ajena", "casino"}: cuántos enlaces hay de cada uno."""
    n = sum(casos.values()); apagadas = n - casos["llega"] - casos["casino"]   # las tres claves suman n
    W, H = {"horizontal": (1600, alto), "vertical": (1080, 1350), "cuadrado": (800, 800), "cabecera": (1200, 858)}[formato]
    L = Lienzo(W, H, escala, letras)
    L.degradado(0, 0, W, H, "#08080a", "#17171c")
    detalle = [f"{casos['no abre']} no abren", f"{casos['en venta'] + casos['vacía']} en venta o vacíos", f"{casos['ajena']} páginas ajenas"]
    if formato == "cabecera":                                                # solo el edificio: el texto lo pone la página
        suelo = edificio(L, 110, 34, 980, casos, prop=.52)
        L.caja(0, suelo, W, 2.4, "#4a4a53")
    elif formato in ("horizontal", "cuadrado"):
        x = W / 2 - 330; y = 52 + (H - 800) / 2
        suelo = edificio(L, x, y, 660, casos)
        L.texto(W / 2, suelo + 46, "Cada ventana es un enlace medido", "AleroTexto", 37, PAPEL, "m")
        if formato == "horizontal":
            grande(L, 200, 330, casos["llega"], "llegan", "llega")               # pocas palabras y grandes: la miniatura se muestra a 280 px
            grande(L, 1400, 330, apagadas, "apagadas", "no abre")
            grande(L, 1400, 600, casos["casino"], "casinos", "casino")
            L.texto(200, suelo + 47, "Estudio Alero", "AleroAncha", 34, PAPEL, "m", aire=-.02)
            L.texto(1400, suelo + 47, "Diciembre 2026", "AleroTexto", 32, GRIS, "m")
    else:
        suelo = edificio(L, 90, 66, 900, casos, prop=.52)
        L.texto(540, suelo + 54, "Cada ventana es un enlace medido", "AleroTexto", 38, PAPEL, "m")
        y = suelo + 164
        dato(L, 90, y, 1.05, ["llega"], casos["llega"], ["con luz: llegan", "al alojamiento"])
        dato(L, 420, y, 1.05, ["no abre"], apagadas, ["apagadas:", *detalle], 30)
        dato(L, 730, y, 1.05, ["casino"], casos["casino"], ["con neón: abrían", "un casino en línea"], 30)
        for i, t in enumerate(pie or []): L.texto(90, H - 56 - (len(pie) - 1 - i) * 32, t, "AleroTexto", 25, GRIS)
        L.texto(990, H - 56, "Estudio Alero", "AleroAncha", 27, PAPEL, "r", aire=-.02)
    L.suma(L.luz, 12, .13); L.suma(L.luz, 60, .14); L.suma(L.neon, 9, .55); L.suma(L.neon, 34, .55)
    ruido = np.random.RandomState(1).normal(0, 1.3, (*L.final[::-1], 1))      # grano fino: evita franjas en el cielo
    return Image.fromarray(np.clip(np.asarray(L.img.resize(L.final, Image.LANCZOS)) + ruido, 0, 255).astype("uint8"))
