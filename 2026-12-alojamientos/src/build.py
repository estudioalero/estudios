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

# Las cifras de los textos salen de los CSV: aquí no se escribe ninguna a mano
_r = pd.read_csv(RAIZ / "data" / "resumen.csv"); _c = lambda t, v: _r[_r.tema.str.startswith(t) & _r.valor.str.startswith(v)].iloc[0]
def _wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z * (p*(1-p)/n + z*z/(4*n*n)) ** .5 / d
    return round(100*p), round(100*(c-h)), round(100*(c+h))
_d = lambda v: int(_c("a dónde lleva", v).cuantos)
F = dict(fichas=int(_c("enlace en la ficha", "sitio propio").de), propio=int(_c("enlace en la ficha", "sitio propio").cuantos), sinmedir=_d("no se pudo"),
         llega=_d("llega"), noabre=_d("no abre"), casino=_d("abre un casino"), venta=_d("dirección"), vacia=_d("página vacía"), ajena=_d("abre otra"))
F["medidos"] = F["propio"] - F["sinmedir"]; F["fallan"] = F["medidos"] - F["llega"]
F["pct"], F["desde"], F["hasta"] = _wilson(F["fallan"], F["medidos"])
for i, v in ((1, "1"), (2, "2")): f = _c("no llega al alojamiento, por tanda", v); F[f"f{i}"], F[f"m{i}"] = int(f.cuantos), int(f.de)
for i, v in (("v", "vigente"), ("n", "no vigente")): f = _c("llega, según registro", v); F[f"l{i}"], F[f"t{i}"] = int(f.cuantos), int(f.de)
F["p1"], F["p2"] = round(100 * F["f1"] / F["m1"]), round(100 * F["f2"] / F["m2"])
assert F["fichas"] == 500 and F["pct"] == 41 and F["casino"] == 3 and F["sinmedir"] == 7, "cambiaron los datos: revisar los titulares en palabras"
def M(t):
    for k, v in F.items(): t = t.replace(f"<<{k}>>", str(v))
    assert "<<" not in t, t; return nf.v4.new_markdown_cell(t)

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
         "vacía": cuenta(destino, "página vacía o en mantención"), "ajena": cuenta(destino, "abre otra página ajena"), "casino": cuenta(destino, "abre un casino en línea")}
propio = muestra[muestra.enlace == "sitio propio"]
medibles = propio[propio.resultado != "no se pudo medir"]
llega = medibles.resultado == "llega al alojamiento"
no_llega = margen(int((~llega).sum()), len(medibles))
jpg = io.BytesIO(); fachada(casos, LETRAS, "cabecera", 1.25).save(jpg, "JPEG", quality=90, subsampling=0)
display(HTML(estilos(LETRAS) + portada(casos, len(muestra), UNIVERSO, (no_llega["desde %"], no_llega["hasta %"]), jpg.getvalue())))
''', LIBRERIA=libreria),
M("""## En tres líneas
1. Sacamos al azar <<fichas>> de las 8.826 fichas de alojamiento del [buscador de Sernatur](https://serviciosturisticos.sernatur.cl/) y abrimos cada sitio propio que declaran.
2. De <<medidos>> enlaces que se pudieron medir, **<<llega>> llegan al alojamiento y <<fallan>> no: <<pct>> %**, con un margen de <<desde>> a <<hasta>> %.
3. De los que no llegan, <<noabre>> no abren, <<venta>> están en venta, <<vacia>> no tienen contenido, <<casino>> abrían un casino en línea y <<ajena>> son páginas ajenas.

## In three lines
1. We drew <<fichas>> random lodging listings out of 8,826 in the directory of Chile's national tourism service and opened each declared website, as a phone would.
2. Of the <<medidos>> links we could measure, **<<llega>> reach the lodging and <<fallan>> do not: <<pct>>%** (95% CI <<desde>> to <<hasta>>%).
3. Of those that fail, <<noabre>> do not open, <<venta>> are for sale, <<vacia>> have no content, <<casino>> opened an online casino and <<ajena>> are unrelated pages.

<div style="border-left:5px solid #ff2d55;padding:4px 0 4px 18px;margin:26px 0">

<strong>Antes de citarlo.</strong> Habla de los alojamientos de ese buscador, no de todas las pymes. Un enlace que no llega puede ser un dato antiguo de la ficha: <strong>no significa que el negocio cerró.</strong> La muestra se amplió después de ver un piloto, y mostramos <a href="#s6">las dos tandas por separado</a>. Ningún negocio aparece identificado.

</div>

## Índice
1. [Solo <<llega>> de <<fichas>> fichas llevan al sitio del alojamiento](#s1)
2. [Cuatro de cada diez no llegan, y tres abrían un casino](#s2)
3. [Con el registro al día, el enlace falla menos](#s3)
4. [Tres de cada cuatro hoteles anotan su sitio](#s4)
5. [Se leen bien en el teléfono, pero pocos muestran precios](#s5)
6. [Las dos tandas dieron un resultado parecido](#s6)
7. [Todas las cifras](#s7), [límites](#s8), [método](#s9) y [cómo citarlo](#s10)"""),
C('''
<<GRAFICOS>>

for datos_letra in LETRAS.values():
    ruta = pathlib.Path(tempfile.mkdtemp()) / "letra.ttf"; ruta.write_bytes(datos_letra); font_manager.fontManager.addfont(str(ruta))

tabla = resumen.apply(lambda f: pd.concat([f[["tema", "valor"]], margen(f.cuantos, f.de)]), axis=1)
PIE = f"{len(muestra)} fichas al azar de 8.826 · 22-dic-2026"

def filas_de(tema, nombres):
    t = tabla[tabla.tema == tema].set_index("valor")
    return [(nombre, *t.loc[valor, ["%", "desde %", "hasta %"]], f"{t.loc[valor, 'cuántos']} de {t.loc[valor, 'de']}") for valor, nombre in nombres.items()]
''', GRAFICOS=graficos),
seccion(1, "Solo <<llega>> de <<fichas>> fichas llevan al sitio del alojamiento",
"Más de la mitad de las fichas no anota un sitio web propio. Entre las que sí lo hacen, siete no dejaron entrar a un lector automático y quedan fuera de la cuenta.",
"More than half of the listings declare no website of their own. Seven sites blocked automated readers and are left out."),
C('''
display(barras([("Fichas sorteadas", len(muestra), NEUTRO), ("Anotan un sitio propio", len(propio), NEUTRO),
        ("Se pudo medir el enlace", len(medibles), NEUTRO), ("El enlace llega al alojamiento", int(llega.sum()), TEXTO)],
       "De la ficha al alojamiento", "Cuántas fichas quedan en cada paso", PIE))
'''),
seccion(2, "Cuatro de cada diez no llegan, y tres abrían un casino",
"Lo más común es que el enlace simplemente no abra. Pero no siempre queda vacío: tres direcciones abrían un casino en línea y otras dos, una página ajena.",
"Most failing links simply do not open. Three opened an online casino and two an unrelated page."),
C('''
display(barras([("Llega al alojamiento", casos["llega"], NEUTRO), ("No abre", casos["no abre"], NO_LLEGA), ("Dirección en venta", casos["en venta"], NO_LLEGA),
        ("Página vacía o en mantención", casos["vacía"], NO_LLEGA), ("Casino en línea", casos["casino"], NO_LLEGA), ("Otra página ajena", casos["ajena"], NO_LLEGA)],
       "A dónde lleva cada enlace", f"{len(medibles)} enlaces medidos. En rosa, los {len(medibles) - int(llega.sum())} que no llegan", PIE))
'''),
M("""**¿Por qué un casino?** Una explicación probable: la dirección se deja de pagar, otra persona la inscribe y el enlace antiguo sigue apuntando ahí. Tres casos alcanzan para decir que ocurre, no para dar un porcentaje de todo el registro. El mismo día avisamos a Sernatur de esas fichas."""),
seccion(3, "Con el registro al día, el enlace falla menos",
"El buscador muestra juntas las fichas que dicen «Registro vigente» y las que dicen «Registro no vigente». Entre las vigentes llegan <<lv>> de <<tv>> enlaces; entre las otras, <<ln>> de <<tn>>.",
"The directory mixes current and non-current registrations. Links from current ones work far more often."),
C(r'''
t = tabla[tabla.tema.str.startswith("llega, según registro")]
display(margenes(filas_de(t.tema.iloc[0], {"vigente": "Registro vigente", "no vigente": "Registro no vigente"}),
         "Enlaces que llegan, según el registro", "El punto es lo medido; la línea,\nel margen del 95 %", PIE))
'''),
M("""**Cómo leerlo.** Parte del problema son fichas antiguas que siguen a la vista. El azar difícilmente explica una diferencia así, como muestra la prueba siguiente."""),
C('''
def dos_proporciones(a, n, b, m):
    p = (a + b) / (n + m); z = (a/n - b/m) / math.sqrt(p*(1-p)*(1/n + 1/m))
    return z, math.erfc(abs(z) / math.sqrt(2))
z, valor_p = dos_proporciones(*t[["cuántos", "de"]].iloc[0], *t[["cuántos", "de"]].iloc[1])
print(f"Comparación de dos proporciones: z = {z:.2f}, valor p {'< 0.001' if valor_p < .001 else f'= {valor_p:.3f}'}")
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
"Miramos la portada de los <<llega>> sitios que llegan. La gran mayoría se adapta al teléfono; uno de cada siete muestra algún precio.",
"Most sites that work are readable on a phone; one in seven shows a price."),
C(r'''
display(margenes(filas_de("portada de los que llegan", {"se adapta al teléfono": "Se adapta al teléfono",
         "teléfono o WhatsApp en un toque": "Llamar o WhatsApp en un toque", "algún precio en la portada": "Muestra algún precio"}),
         "Qué tiene la portada", f"{len(sitios)} sitios que llegan. El punto es lo medido;\nla línea, el margen del 95 %", PIE))
'''),
M("""**Son mínimos.** No revisamos las páginas interiores: un sitio puede mostrar sus precios más adentro."""),
seccion(6, "Las dos tandas dieron un resultado parecido",
"Primero medimos 250 fichas, como piloto. **Después de ver ese resultado decidimos ampliar** con otras 250. Es el mismo sorteo, que siguió donde había quedado, con el mismo criterio. En la primera no llegó el <<p1>> %; en la segunda, el <<p2>> %: caben dentro del mismo margen.",
"We measured 250 listings as a pilot and, after seeing that result, decided to add 250 more from the same draw, with the same criteria. Both batches agree within the margin."),
C(r'''
tanda = filas_de("no llega al alojamiento, por tanda (sin los no medibles)", {"1 (piloto)": "Primera tanda (piloto)", "2 (ampliación)": "Segunda tanda (ampliación)"})
juntas = ("Las dos juntas", *no_llega[["%", "desde %", "hasta %"]], f"{no_llega['cuántos']} de {no_llega['de']}")
display(margenes(tanda + [juntas], "Enlaces que no llegan, por tanda", "El punto es lo medido; la línea,\nel margen del 95 %", PIE))
'''),
M("""**Los tres casinos salieron en la primera tanda y ninguno en la segunda.** Por eso damos el conteo, <<casino>> de <<medidos>>, y no un porcentaje de casinos para todo el registro.

**Si viste la versión 0.1:** el piloto tenía 249 fichas porque una no abrió. La recuperamos después, y por eso la primera tanda da <<f1>> de <<m1>> y no 47 de 105."""),
seccion(7, "Todas las cifras, con su margen",
"El titular de <<pct>> % se calcula sobre los <<medidos>> enlaces medidos. En «A dónde lleva el enlace», la base son los <<propio>> sitios anotados, incluidos los <<sinmedir>> que no se pudieron medir.",
"The headline <<pct>>% uses the <<medidos>> measured links. The outcome rows use all <<propio>> declared websites, including <<sinmedir>> that could not be measured."),
C('''
principales = [("cifras principales", "la ficha declara un sitio propio", *margen(len(propio), len(muestra))),
               ("cifras principales", "el enlace llega al alojamiento", *margen(int(llega.sum()), len(medibles))),
               ("cifras principales", "el enlace no llega al alojamiento", *no_llega)]
orden = {t: i for i, t in enumerate(tabla.tema.unique())}; tabla = tabla.sort_values("tema", key=lambda c: c.map(orden), kind="stable")
mayuscula = lambda s: s[0].upper() + s[1:]
display(HTML(tabla_html([(mayuscula(g), mayuscula(r), *v) for g, r, *v in principales + list(tabla.itertuples(index=False, name=None))])))
'''),
M("""<a id="s8"></a>

## <span style="font-family:'Alero Serif',Georgia,serif;display:block;text-wrap:balance;font-size:clamp(28px,5.6vw,38px);line-height:1.06;font-weight:400;letter-spacing:-.01em">Límites</span>

- **Representa** a los alojamientos que muestra el buscador de Sernatur. **No representa** a todas las pymes, ni a los alojamientos que no están ahí.
- Un enlace que no llega puede ser un dato antiguo de la ficha: **no significa que el negocio cerró** ni que no tenga otro sitio.
- Se midió un solo día. Ocho fallas que podían ser pasajeras se probaron de nuevo más tarde, con el mismo resultado; las direcciones que no existen se confirmaron en dos servicios públicos distintos.
- Siete sitios no dejaron entrar a un lector automático. No se insistió y quedan fuera del porcentaje.
- Teléfono, WhatsApp y precio se buscaron solo en la portada: son mínimos.
- La muestra se amplió después de ver el resultado del piloto; por eso las dos tandas van por separado. El piloto mismo pasó de 200 a 250 fichas con resultados parciales a la vista.
- Hay cadenas de hoteles en la muestra: no es un estudio solo de negocios chicos.

*It represents lodgings in that directory, not all Chilean small businesses. A failing link may be an outdated listing; it does not mean the business closed. Single day. The sample was extended after seeing the pilot. Includes chain hotels.*"""),
M("""<a id="s9"></a>

## <span style="font-family:'Alero Serif',Georgia,serif;display:block;text-wrap:balance;font-size:clamp(28px,5.6vw,38px);line-height:1.06;font-weight:400;letter-spacing:-.01em">Método</span>

Sorteo simple entre todas las fichas de «Alojamiento turístico», en dos tandas de 250. Un programa abrió cada sitio una vez, como lo haría un teléfono, con 5 segundos o más entre uno y otro y sin saltar protecciones; las fallas dudosas se probaron dos veces. Al buscador de Sernatur le pedimos una ficha cada 9 segundos en la segunda tanda. Lo dudoso se revisó a mano en su captura.

**Margen de error.** Intervalo de Wilson al 95 %, que funciona bien con muestras chicas y porcentajes cercanos a 0. No descontamos el tamaño del universo, así que queda apenas más ancho de lo necesario.

**Privacidad.** Las filas no llevan nombre, dirección web, comuna, región ni tipo de alojamiento, y ninguna combinación de columnas se repite en menos de 5 filas. La celda siguiente lo comprueba, junto con que los CSV calcen entre sí.

*A program opened each website once, as a phone would, at least 5 seconds apart and without bypassing protections. Doubtful failures were tried twice and doubtful results checked by hand. Margins are 95% Wilson intervals.*"""),
C('''
assert len(muestra) == 500 and len(sitios) == cuenta(destino, "llega al alojamiento") == int(llega.sum())
assert len(propio) == cuenta("enlace en la ficha", "sitio propio") == resumen[resumen.tema == destino].cuantos.sum()
assert sum(casos.values()) == len(medibles)
assert muestra.value_counts().min() >= 5 and sitios.value_counts().min() >= 5
assert cuenta("no llega al alojamiento, por tanda (sin los no medibles)", "1 (piloto)") + cuenta("no llega al alojamiento, por tanda (sin los no medibles)", "2 (ampliación)") == no_llega["cuántos"]
print("Todo calza. Mínimo de repeticiones:", muestra.value_counts().min(), "y", sitios.value_counts().min())
'''),
M("""<a id="s10"></a>

## <span style="font-family:'Alero Serif',Georgia,serif;display:block;text-wrap:balance;font-size:clamp(28px,5.6vw,38px);line-height:1.06;font-weight:400;letter-spacing:-.01em">Cómo citarlo</span>"""),
C('''
display(HTML(f"""<div class="ea ea-cierre">
<p>Estudio Alero (2026). ¿A dónde llevan los enlaces del buscador oficial de alojamientos de Chile? Versión 1.0. <<DATASET>></p>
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
         "vacía": int(t["página vacía o en mantención"]), "ajena": int(t["abre otra página ajena"]), "casino": int(t["abre un casino en línea"])}
SAL = RAIZ / "images"; SAL.mkdir(exist_ok=True)
def guarda(im, nombre): im.save(SAL / nombre, quality=93, subsampling=0, optimize=True); print(nombre, im.size, (SAL / nombre).stat().st_size // 1024, "KB")
guarda(fachada(casos, letras, escala=1.5), "cover-2400x1200.jpg")                          # Kaggle: portada 2:1; su miniatura es el cuadrado del centro
guarda(fachada(casos, letras, "cuadrado", 1.5), "thumbnail-1200x1200.jpg")
guarda(fachada(casos, letras, escala=.8), "github-1280x640.jpg")
guarda(fachada(casos, letras, escala=.75, alto=836), "linkedin-link-1200x627.jpg")
guarda(fachada(casos, letras, "vertical", 1, pie=[f"{F['fallan']} de {F['medidos']} enlaces no llegan. {F['fichas']} fichas al azar del buscador", "oficial de alojamientos de Chile, 22-dic-2026.", f"Margen: {F['desde']} a {F['hasta']} %."]), "linkedin-post-1080x1350.jpg")
