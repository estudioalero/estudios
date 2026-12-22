"""Rehace todo desde data/: el notebook (corrido completo) y las imágenes.
Salen dos copias con el mismo contenido: la de esta carpeta importa el código de src/, para que GitHub la muestre limpia,
y la de kaggle/ lo lleva adentro, porque allá el notebook es un solo archivo.
Uso: python src/build.py            Requiere: ver requirements.txt"""
import base64, json, pathlib, re, sys, zlib
import nbformat as nf
import pandas as pd
from nbclient import NotebookClient
sys.dont_write_bytecode = True
SRC = pathlib.Path(__file__).resolve().parent; RAIZ = SRC.parent
sys.path.insert(0, str(SRC))
from fachada import fachada
LETRAS = json.loads((SRC / "fonts" / "fonts.json").read_text())
REPO = "https://github.com/estudioalero/estudios"
DATASET = "https://www.kaggle.com/datasets/estudioalero/alojamientos-chile-enlaces"
parte = lambda n: (SRC / n).read_text(encoding="utf-8").strip()
M = nf.v4.new_markdown_cell
def C(t, **cambios):
    for k, v in cambios.items(): t = t.replace(f"<<{k}>>", v)
    c = nf.v4.new_code_cell(re.sub(r"\n{3,}", "\n\n", t.strip()))
    c.metadata.update({"_kg_hide-input": True, "jupyter": {"source_hidden": True}, "tags": ["hide-input"]}); return c   # código oculto

def seccion(n, hallazgo, texto, ingles):
    """Cada sección abre con el hallazgo en una frase. El estilo va en la línea: así pasa en Kaggle, y en GitHub queda un título normal."""
    return M(f"""<a id="s{n}"></a>

## <span style="font-family:'Alero Serif',Georgia,serif;display:block;text-wrap:balance;font-size:clamp(28px,5.6vw,38px);line-height:1.06;font-weight:400;letter-spacing:-.01em">{hallazgo}</span>

{texto}

*{ingles}*""")

LIBRERIA = """# Letras Archivo e Instrument Serif (licencia OFL), recortadas a los signos que se usan aquí
LETRAS = {k: zlib.decompress(base64.b85decode(v)) for k, v in {
""" + "\n".join(f'    "{k}": "{v}",' for k, v in LETRAS.items()) + """
}.items()}

""" + parte("fachada.py") + "\n\n" + parte("portada.py")
IMPORTA = """# El dibujo, la portada y los gráficos están en src/
import json, sys; sys.path.insert(0, "src")
from fachada import *; from portada import *; from graficos import *
LETRAS = {k: zlib.decompress(base64.b85decode(v)) for k, v in json.loads(pathlib.Path("src/fonts/fonts.json").read_text()).items()}"""

def notebook(libreria, graficos): return nf.v4.new_notebook(cells=[
C('''
# La portada la dibuja este código desde los totales de la tabla: si cambian los datos, cambia el edificio.
import base64, io, math, pathlib, tempfile, zlib
import pandas as pd
from IPython.display import HTML, display

# Busca los CSV junto al notebook o en Kaggle
lugares = [pathlib.Path("data"), pathlib.Path(".")] + [p.parent for p in pathlib.Path("/kaggle/input").glob("**/muestra.csv")]
BASE = next(p for p in lugares if (p / "muestra.csv").exists())
muestra, sitios, resumen = [pd.read_csv(BASE / f"{n}.csv") for n in ("muestra", "sitios_que_llegan", "resumen")]
UNIVERSO = 8826   # alojamientos que mostraba el buscador el 22-dic-2026
cuenta = lambda tema, valor: int(resumen[(resumen.tema == tema) & (resumen.valor == valor)].cuantos.iloc[0])

def margen(k, n, z=1.96):
    """Intervalo de Wilson al 95 %."""
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d
    h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return pd.Series({"cuántos": k, "de": n, "%": round(100*p), "desde %": round(100*(c-h)), "hasta %": round(100*(c+h))})

<<LIBRERIA>>

destino = "a dónde lleva el enlace"
casos = {"llega": cuenta(destino, "llega al alojamiento"), "no abre": cuenta(destino, "no abre"), "en venta": cuenta(destino, "dirección en venta"),
         "vacía": cuenta(destino, "página vacía o en mantención"), "casino": cuenta(destino, "abre un casino en línea")}
propio = muestra[muestra.enlace == "sitio propio"]
medibles = propio[propio.resultado != "no se pudo medir"]
llega = medibles.resultado == "llega al alojamiento"
no_llega = margen(int((~llega).sum()), len(medibles))
jpg = io.BytesIO(); fachada(casos, LETRAS, "cabecera", 1.25).save(jpg, "JPEG", quality=90, subsampling=0)
display(HTML(estilos(LETRAS) + portada(casos, len(muestra), UNIVERSO, (no_llega["desde %"], no_llega["hasta %"]), jpg.getvalue())))
''', LIBRERIA=libreria),
M("""## En tres líneas
1. Sacamos al azar 249 de las 8.826 fichas de alojamiento del [buscador de Sernatur](https://serviciosturisticos.sernatur.cl/) y abrimos una vez cada sitio propio que declaran.
2. De 105 enlaces que se pudieron medir, **58 llegan al alojamiento y 47 no: 45 %**, con un margen de 36 a 54 %.
3. De los que no llegan, 40 no abren, 3 abren un casino en línea, 2 están en venta y 2 no tienen contenido.

## In three lines
1. We drew 249 random lodging listings out of 8,826 in the directory of Chile's national tourism service and opened each declared website once, as a phone would.
2. Of the 105 links we could measure, **58 reach the lodging and 47 do not: 45%** (95% CI 36 to 54%).
3. Of those that fail, 40 do not open, 3 open an online casino, 2 are for sale and 2 have no content.

<div style="border-left:5px solid #ff2d55;padding:4px 0 4px 18px;margin:26px 0">

<strong>Antes de citarlo.</strong> Es un piloto y habla de los alojamientos de ese buscador, no de todas las pymes. Un enlace que no llega puede ser un dato antiguo de la ficha: <strong>no significa que el negocio cerró.</strong> Ningún negocio aparece identificado.

</div>

## Índice
1. [Solo 58 de 249 fichas llevan al sitio del alojamiento](#s1)
2. [Casi la mitad no llega, y tres abren un casino](#s2)
3. [Con el registro al día, el enlace falla menos](#s3)
4. [Tres de cada cuatro hoteles anotan su sitio](#s4)
5. [Se leen bien en el teléfono, pero pocos muestran precios](#s5)
6. [Todas las cifras](#s6), [límites](#s7), [método](#s8) y [cómo citarlo](#s9)"""),
C('''
<<GRAFICOS>>

for datos_letra in LETRAS.values():
    ruta = pathlib.Path(tempfile.mkdtemp()) / "letra.ttf"; ruta.write_bytes(datos_letra); font_manager.fontManager.addfont(str(ruta))

tabla = resumen.apply(lambda f: pd.concat([f[["tema", "valor"]], margen(f.cuantos, f.de)]), axis=1)
PIE = "249 fichas al azar de 8.826 · piloto, 22-dic-2026"

def filas_de(tema, nombres):
    t = tabla[tabla.tema == tema].set_index("valor")
    return [(nombre, *t.loc[valor, ["%", "desde %", "hasta %"]], f"{t.loc[valor, 'cuántos']} de {t.loc[valor, 'de']}") for valor, nombre in nombres.items()]
''', GRAFICOS=graficos),
seccion(1, "Solo 58 de 249 fichas llevan al sitio del alojamiento",
"Más de la mitad de las fichas no anota ningún sitio web propio. Entre las que sí lo hacen, cuatro no dejaron entrar a un lector automático y quedan fuera de la cuenta.",
"More than half of the listings declare no website of their own. Four sites blocked automated readers and are left out."),
C('''
display(barras([("Fichas sorteadas", len(muestra), NEUTRO), ("Anotan un sitio propio", len(propio), NEUTRO),
        ("Se pudo medir el enlace", len(medibles), NEUTRO), ("El enlace llega al alojamiento", int(llega.sum()), TEXTO)],
       "De la ficha al alojamiento", "Cuántas fichas quedan en cada paso", PIE))
'''),
seccion(2, "Casi la mitad no llega, y tres abren un casino",
"Lo más común es que el enlace simplemente no abra. Pero no siempre queda vacío: tres direcciones hoy muestran un casino en línea.",
"Most failing links simply do not open. Three now show an online casino."),
C('''
display(barras([("Llega al alojamiento", casos["llega"], NEUTRO), ("No abre", casos["no abre"], NO_LLEGA), ("Abre un casino en línea", casos["casino"], NO_LLEGA),
        ("Dirección en venta", casos["en venta"], NO_LLEGA), ("Página vacía o en mantención", casos["vacía"], NO_LLEGA)],
       "A dónde lleva cada enlace", f"{len(medibles)} enlaces medidos. En rosa, los {len(medibles) - int(llega.sum())} que no llegan", PIE))
'''),
M("""**¿Por qué un casino?** Una explicación probable: la dirección se deja de pagar, otra persona la inscribe y el enlace antiguo sigue apuntando ahí. Tres casos alcanzan para decir que ocurre, no para dar un porcentaje."""),
seccion(3, "Con el registro al día, el enlace falla menos",
"El buscador muestra juntas las fichas que dicen «Registro vigente» y las que dicen «Registro no vigente». Entre las vigentes llegan 3 de cada 4 enlaces; entre las otras, menos de la mitad.",
"The directory mixes current and non-current registrations. Links from current ones work far more often."),
C(r'''
t = tabla[tabla.tema.str.startswith("llega, según registro")]
display(margenes(filas_de(t.tema.iloc[0], {"vigente": "Registro vigente", "no vigente": "Registro no vigente"}),
         "Enlaces que llegan, según el registro", "El punto es lo medido; la línea,\nel margen del 95 %", PIE))
'''),
M("""**Cómo leerlo.** Parte del problema son fichas antiguas que siguen a la vista. Los márgenes son anchos porque hay pocos casos, pero la diferencia se sostiene, como muestra la prueba siguiente."""),
C('''
def dos_proporciones(a, n, b, m):
    p = (a + b) / (n + m); z = (a/n - b/m) / math.sqrt(p*(1-p)*(1/n + 1/m))
    return z, math.erfc(abs(z) / math.sqrt(2))
z, valor_p = dos_proporciones(*t[["cuántos", "de"]].iloc[0], *t[["cuántos", "de"]].iloc[1])
print(f"Comparación de dos proporciones: z = {z:.2f}, valor p = {valor_p:.3f}")
'''),
seccion(4, "Tres de cada cuatro hoteles anotan su sitio",
"Las cabañas y los hostales lo hacen mucho menos: cerca de uno de cada tres. Este gráfico habla de tener un sitio anotado, no de que funcione.",
"Hotels declare a website far more often than cabins or hostels. This is about declaring one, not about it working."),
C(r'''
display(margenes(filas_de("tiene sitio propio en la ficha, según tipo", {"Hotel, lodge o apart hotel": "Hotel, lodge o apart hotel",
         "Cabañas o camping": "Cabañas o camping", "Hostal, hostería o residencial": "Hostal, hostería o residencial"}),
         "Fichas con sitio propio, según tipo", "El punto es lo medido; la línea,\nel margen del 95 %", PIE))
'''),
seccion(5, "Se leen bien en el teléfono, pero pocos muestran precios",
"Miramos la portada de los 58 sitios que llegan. La gran mayoría se adapta al teléfono; uno de cada cinco muestra algún precio.",
"Most sites that work are readable on a phone; one in five shows a price."),
C(r'''
display(margenes(filas_de("portada de los que llegan", {"se adapta al teléfono": "Se adapta al teléfono",
         "teléfono o WhatsApp en un toque": "Llamar o WhatsApp en un toque", "algún precio en la portada": "Muestra algún precio"}),
         "Qué tiene la portada", "58 sitios que llegan. El punto es lo medido;\nla línea, el margen del 95 %", PIE))
'''),
M("""**Son mínimos.** No revisamos las páginas interiores: un sitio puede mostrar sus precios más adentro."""),
seccion(6, "Todas las cifras, con su margen",
"El titular de 45 % se calcula sobre los 105 enlaces medidos. En «A dónde lleva el enlace», la base son los 109 sitios anotados, incluidos los 4 que no se pudieron medir.",
"The headline 45% uses the 105 measured links. The outcome rows use all 109 declared websites, including 4 that could not be measured."),
C('''
principales = [("cifras principales", "la ficha declara un sitio propio", *margen(len(propio), len(muestra))),
               ("cifras principales", "el enlace llega al alojamiento", *margen(int(llega.sum()), len(medibles))),
               ("cifras principales", "el enlace no llega al alojamiento", *no_llega)]
mayuscula = lambda s: s[0].upper() + s[1:]
display(HTML(tabla_html([(mayuscula(g), mayuscula(r), *v) for g, r, *v in principales + list(tabla.itertuples(index=False, name=None))])))
'''),
M("""<a id="s7"></a>

## <span style="font-family:'Alero Serif',Georgia,serif;display:block;text-wrap:balance;font-size:clamp(28px,5.6vw,38px);line-height:1.06;font-weight:400;letter-spacing:-.01em">Límites</span>

- **Representa** a los alojamientos que muestra el buscador de Sernatur. **No representa** a todas las pymes, ni a los alojamientos que no están ahí.
- Un enlace que no llega puede ser un dato antiguo de la ficha: **no significa que el negocio cerró** ni que no tenga otro sitio.
- Cada sitio se abrió una vez, un solo día. Cinco fallas que podían ser pasajeras se probaron de nuevo más tarde, con el mismo resultado; las direcciones que no existen se confirmaron en dos servicios públicos distintos.
- 4 sitios no dejaron entrar a un lector automático. No se insistió y quedan fuera del porcentaje.
- Teléfono, WhatsApp y precio se buscaron solo en la portada: son mínimos.
- Hay cadenas de hoteles en la muestra: no es un estudio solo de negocios chicos.

*It represents lodgings in that directory, not all Chilean small businesses. A failing link may be an outdated listing; it does not mean the business closed. One visit, one day. Includes chain hotels.*"""),
M("""<a id="s8"></a>

## <span style="font-family:'Alero Serif',Georgia,serif;display:block;text-wrap:balance;font-size:clamp(28px,5.6vw,38px);line-height:1.06;font-weight:400;letter-spacing:-.01em">Método</span>

Sorteo simple entre todas las fichas de «Alojamiento turístico». Un programa abrió cada sitio una sola vez, como lo haría un teléfono, con 5 segundos o más entre uno y otro y sin saltar protecciones. Lo dudoso se revisó a mano en su captura.

**Margen de error.** Intervalo de Wilson al 95 %, que funciona bien con muestras chicas y porcentajes cercanos a 0. No descontamos el tamaño del universo, así que queda apenas más ancho de lo necesario.

**Privacidad.** Las filas no llevan nombre, dirección web, comuna, región ni tipo de alojamiento, y ninguna combinación de columnas se repite en menos de 4 filas. La celda siguiente lo comprueba, junto con que los CSV calcen entre sí.

*A program opened each website once, as a phone would, at least 5 seconds apart and without bypassing protections. Doubtful results were checked by hand. Margins are 95% Wilson intervals.*"""),
C('''
assert len(muestra) == 249 and len(sitios) == cuenta(destino, "llega al alojamiento") == int(llega.sum())
assert len(propio) == cuenta("enlace en la ficha", "sitio propio") == resumen[resumen.tema == destino].cuantos.sum()
assert sum(casos.values()) == len(medibles)
assert muestra.value_counts().min() >= 4 and sitios.value_counts().min() >= 4
print("Todo calza. Mínimo de repeticiones:", muestra.value_counts().min(), "y", sitios.value_counts().min())
'''),
M("""<a id="s9"></a>

## <span style="font-family:'Alero Serif',Georgia,serif;display:block;text-wrap:balance;font-size:clamp(28px,5.6vw,38px);line-height:1.06;font-weight:400;letter-spacing:-.01em">Cómo citarlo</span>"""),
C('''
display(HTML(f"""<div class="ea ea-cierre">
<p>Estudio Alero (2026). ¿A dónde llevan los enlaces del buscador oficial de alojamientos de Chile? Piloto, versión 0.1. <<DATASET>></p>
<p>Dataset y textos con licencia <a href="https://creativecommons.org/licenses/by/4.0/deed.es">CC BY 4.0</a>: se pueden usar citando la fuente. Código con licencia MIT. Los CSV, el código y el historial de cambios están en <a href="<<REPO>>">GitHub</a>.</p>
<p>Fuente de las fichas: buscador público de servicios turísticos de Sernatur. Este trabajo no es de Sernatur ni cuenta con su respaldo.</p>
<p>¿Viste un error? Escríbenos a hola@estudioalero.com.</p>
<p class="marca">Estudio Alero</p></div>"""))
''', REPO=REPO, DATASET=DATASET),
])
def corre(nb, destino):
    nb.metadata.update(kernelspec={"name": "python3", "display_name": "Python 3", "language": "python"}, language_info={"name": "python"})
    for i, c in enumerate(nb.cells): c["id"] = f"celda-{i:02d}"
    NotebookClient(nb, timeout=180, resources={"metadata": {"path": str(RAIZ)}}).execute()
    for c in nb.cells:
        if c.cell_type == "code": c.metadata.pop("execution", None)
    destino.parent.mkdir(exist_ok=True); nf.write(nb, destino)

corre(notebook(IMPORTA, ""), RAIZ / "enlaces-alojamientos-chile.ipynb")
corre(notebook(LIBRERIA, parte("graficos.py")), RAIZ / "kaggle" / "enlaces-alojamientos-chile.ipynb")

# Imágenes sueltas
letras = {k: zlib.decompress(base64.b85decode(v)) for k, v in LETRAS.items()}
t = pd.read_csv(RAIZ / "data" / "resumen.csv").query("tema == 'a dónde lleva el enlace'").set_index("valor").cuantos
casos = {"llega": int(t["llega al alojamiento"]), "no abre": int(t["no abre"]), "en venta": int(t["dirección en venta"]),
         "vacía": int(t["página vacía o en mantención"]), "casino": int(t["abre un casino en línea"])}
SAL = RAIZ / "images"; SAL.mkdir(exist_ok=True)
def guarda(im, nombre): im.save(SAL / nombre, quality=93, subsampling=0, optimize=True); print(nombre, im.size, (SAL / nombre).stat().st_size // 1024, "KB")
guarda(fachada(casos, letras, escala=1.5), "cover-2400x1200.jpg")                          # Kaggle: portada 2:1; su miniatura es el cuadrado del centro
guarda(fachada(casos, letras, "cuadrado", 1.5), "thumbnail-1200x1200.jpg")
guarda(fachada(casos, letras, escala=.8), "github-1280x640.jpg")
guarda(fachada(casos, letras, escala=.75, alto=836), "linkedin-link-1200x627.jpg")
guarda(fachada(casos, letras, "vertical", 1, pie=["105 enlaces de 249 fichas al azar del buscador", "oficial de alojamientos de Chile, 22-dic-2026.", "Piloto. Margen: 36 a 54 %."]), "linkedin-post-1080x1350.jpg")
