"""Rehace todo desde data/: el notebook (corrido completo) y las imágenes.
Uso: python src/build.py            Requiere: pandas, matplotlib, pillow, nbformat, nbclient, ipykernel."""
import base64, json, pathlib, sys, zlib
import nbformat as nf
import pandas as pd
from nbclient import NotebookClient
sys.dont_write_bytecode = True
SRC = pathlib.Path(__file__).resolve().parent; RAIZ = SRC.parent
sys.path.insert(0, str(SRC))
from fachada import fachada
LETRAS = json.loads((SRC / "fonts" / "fonts.json").read_text())
CODIGO = "https://github.com/estudioalero/estudios"
fachada_py, graficos_py = [(SRC / n).read_text(encoding="utf-8").strip() for n in ("fachada.py", "graficos.py")]

M = lambda t: nf.v4.new_markdown_cell(t)
def C(t):
    c = nf.v4.new_code_cell(t)
    c.metadata.update({"_kg_hide-input": True, "jupyter": {"source_hidden": True}, "tags": ["hide-input"]}); return c   # código plegado
PIE = "249 fichas al azar de 8.826 · piloto, 22-dic-2026"

nb = nf.v4.new_notebook(cells=[
C(f'''# Esta portada no es una foto: la dibuja este código a partir de los totales de la tabla.
import base64, io, math, pathlib, zlib
import pandas as pd
from IPython.display import Image as Imagen, display

# Busca las tablas junto al notebook o en Kaggle
lugares = [pathlib.Path("data"), pathlib.Path(".")] + [p.parent for p in pathlib.Path("/kaggle/input").glob("**/muestra.csv")]
BASE = next(p for p in lugares if (p / "muestra.csv").exists())
muestra = pd.read_csv(BASE / "muestra.csv")
sitios = pd.read_csv(BASE / "sitios_que_llegan.csv")
resumen = pd.read_csv(BASE / "resumen.csv")
UNIVERSO = 8826   # alojamientos que mostraba el buscador el 22-dic-2026
cuenta = lambda tema, valor: int(resumen[(resumen.tema == tema) & (resumen.valor == valor)].cuantos.iloc[0])

# Letras Archivo e Instrument Serif (licencia OFL), recortadas a los signos que se usan aquí
LETRAS = {{k: zlib.decompress(base64.b85decode(v)) for k, v in {{
{chr(10).join(f'    "{k}": "{v}",' for k, v in LETRAS.items())}
}}.items()}}

{fachada_py}

destino = "a dónde lleva el enlace"
casos = {{"llega": cuenta(destino, "llega al alojamiento"), "no abre": cuenta(destino, "no abre"), "en venta": cuenta(destino, "dirección en venta"),
         "vacía": cuenta(destino, "página vacía o en mantención"), "casino": cuenta(destino, "abre un casino en línea")}}
hoja_png = io.BytesIO(); fachada(casos, LETRAS, escala=.9).save(hoja_png, "PNG", optimize=True)
display(Imagen(data=hoja_png.getvalue()))'''),
M("""# ¿A dónde llevan los enlaces del buscador oficial de alojamientos?
**Estudio Alero** · Piloto, versión 0.1 · Medido el 22 de diciembre de 2026

**En tres líneas**
1. Sacamos al azar 249 de las 8.826 fichas de alojamiento del [buscador de Sernatur](https://serviciosturisticos.sernatur.cl/) y abrimos una vez, como lo haría un teléfono, cada sitio propio que declaran.
2. De 105 enlaces que se pudieron medir, **58 llegan al alojamiento y 47 no: 45 %**, con un margen de 36 a 54 %.
3. De los que no llegan, 40 no abren, 3 abren un casino en línea, 2 están en venta y 2 no tienen contenido.

**In three lines**
1. *We drew 249 random lodging listings out of 8,826 in the directory of Chile's national tourism service and opened each declared website once, as a phone would.*
2. *Of the 105 links we could measure, **58 reach the lodging and 47 do not: 45%** (95% CI 36 to 54%).*
3. *Of those that fail, 40 do not open, 3 open an online casino, 2 are for sale and 2 have no content.*

> **Antes de citarlo:** es un piloto. Habla de los alojamientos de ese buscador, no de todas las pymes. Un enlace que no llega puede ser un dato antiguo de la ficha: **no significa que el negocio cerró.** Ningún negocio aparece identificado."""),
M("""## Índice
1. [De la ficha al alojamiento](#paso1)
2. [A dónde llevan](#paso2)
3. [El registro vigente hace diferencia](#paso3)
4. [Quién anota un sitio propio](#paso4)
5. [Qué encuentra quien sí llega](#paso5)
6. [Todas las cifras, con su margen](#paso6)
7. [Límites](#paso7)
8. [Cómo se midió y cómo se comprueba](#paso8)
9. [Cómo citarlo](#paso9)

*El código está oculto: se puede abrir en cada gráfico y volver a correr. / Code is folded; every chart can be opened and re-run.*"""),
C(f'''{graficos_py}

for datos_letra in LETRAS.values():
    ruta = pathlib.Path(__import__("tempfile").mkdtemp()) / "letra.ttf"; ruta.write_bytes(datos_letra); font_manager.fontManager.addfont(str(ruta))

def margen(k, n, z=1.96):
    """Intervalo de Wilson al 95 %."""
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d
    h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return pd.Series({{"cuántos": k, "de": n, "%": round(100*p), "desde %": round(100*(c-h)), "hasta %": round(100*(c+h))}})

tabla = resumen.apply(lambda f: pd.concat([f[["tema", "valor"]], margen(f.cuantos, f.de)]), axis=1)
propio = muestra[muestra.enlace == "sitio propio"]
medibles = propio[propio.resultado != "no se pudo medir"]
llega = medibles.resultado == "llega al alojamiento"
PIE = "{PIE}"

def filas_de(tema, nombres):
    t = tabla[tabla.tema == tema].set_index("valor")
    return [(nombre, *t.loc[valor, ["%", "desde %", "hasta %"]], f"{{t.loc[valor, 'cuántos']}} de {{t.loc[valor, 'de']}}") for valor, nombre in nombres.items()]'''),
M("""<a id="paso1"></a>
## 1. De la ficha al alojamiento
Más de la mitad de las fichas no anota ningún sitio web propio. Entre las que sí lo hacen, cuatro sitios no dejaron entrar a un lector automático y quedan fuera de la cuenta.

*More than half of the listings declare no website of their own. Four sites blocked automated readers and are left out.*"""),
C('''barras([("Fichas sorteadas", len(muestra), NEUTRO), ("Anotan un sitio propio", len(propio), NEUTRO),
        ("Se pudo medir el enlace", len(medibles), NEUTRO), ("El enlace llega al alojamiento", int(llega.sum()), TEXTO)],
       f"De {len(muestra)} fichas, {int(llega.sum())} llevan\\nal sitio del alojamiento", "Cuántas fichas quedan en cada paso", PIE)'''),
M("""<a id="paso2"></a>
## 2. A dónde llevan
Lo más común es que el enlace simplemente no abra. Pero no siempre queda vacío: tres direcciones hoy muestran un casino en línea. Una explicación probable es que la dirección se deja de pagar, otra persona la inscribe y el enlace antiguo sigue apuntando ahí.

Tres casos alcanzan para decir que ocurre, no para dar un porcentaje.

*Most failing links simply do not open. Three now show an online casino: enough to say it happens, not enough for a rate.*"""),
C('''g = [("Llega al alojamiento", casos["llega"], NEUTRO), ("No abre", casos["no abre"], NO_LLEGA), ("Abre un casino en línea", casos["casino"], NO_LLEGA),
     ("Dirección en venta", casos["en venta"], NO_LLEGA), ("Página vacía o en mantención", casos["vacía"], NO_LLEGA)]
barras(g, f"{len(medibles) - int(llega.sum())} de {len(medibles)} enlaces no llegan", f"A dónde lleva cada uno de los {sum(casos.values())} enlaces medidos.\\nEn rosa, los que no llegan", PIE)'''),
M("""<a id="paso3"></a>
## 3. El registro vigente hace diferencia
El buscador muestra juntas las fichas que dicen «Registro vigente» y las que dicen «Registro no vigente». Entre las vigentes llegan 3 de cada 4 enlaces; entre las otras, menos de la mitad. Parte del problema, entonces, son fichas antiguas que siguen a la vista.

*The directory mixes current and non-current registrations. Links from current ones work far more often.*"""),
C('''t = tabla[tabla.tema.str.startswith("llega, según registro")]
def dos_proporciones(a, n, b, m):
    p = (a + b) / (n + m); z = (a/n - b/m) / math.sqrt(p*(1-p)*(1/n + 1/m))
    return z, math.erfc(abs(z) / math.sqrt(2))
z, valor_p = dos_proporciones(*t[["cuántos", "de"]].iloc[0], *t[["cuántos", "de"]].iloc[1])
display(margenes(filas_de(t.tema.iloc[0], {"vigente": "Registro vigente", "no vigente": "Registro no vigente"}),
                 "Con el registro al día,\\nel enlace falla menos", "Enlaces que llegan al alojamiento.\\nEl punto es lo medido; la línea, el margen del 95 %", PIE))
print(f"Comparación de dos proporciones: z = {z:.2f}, valor p = {valor_p:.3f}")'''),
M("""<a id="paso4"></a>
## 4. Quién anota un sitio propio
Los hoteles lo hacen mucho más que las cabañas y los hostales. Este gráfico habla de tener un sitio anotado, no de que funcione.

*Hotels declare a website far more often than cabins or hostels. This is about declaring one, not about it working.*"""),
C('''margenes(filas_de("tiene sitio propio en la ficha, según tipo", {"Hotel, lodge o apart hotel": "Hotel, lodge o apart hotel",
         "Cabañas o camping": "Cabañas o camping", "Hostal, hostería o residencial": "Hostal, hostería o residencial"}),
         "Tres de cada cuatro hoteles\\nanotan su sitio", "Fichas con sitio propio, según tipo de alojamiento.\\nEl punto es lo medido; la línea, el margen del 95 %", PIE)'''),
M("""<a id="paso5"></a>
## 5. Qué encuentra quien sí llega
Miramos solo la portada de los 58 sitios que llegan. Casi todos se leen bien en un teléfono; pocos muestran algún precio. Como no revisamos las páginas interiores, son mínimos.

*Home pages only, so these are lower bounds.*"""),
C('''margenes(filas_de("portada de los que llegan", {"se adapta al teléfono": "Se adapta al teléfono",
         "teléfono o WhatsApp en un toque": "Llamar o WhatsApp en un toque", "algún precio en la portada": "Muestra algún precio"}),
         "Se ven bien en el teléfono,\\npero pocos muestran precios", "Qué tiene la portada de los 58 sitios que llegan.\\nEl punto es lo medido; la línea, el margen del 95 %", PIE)'''),
M("""<a id="paso6"></a>
## 6. Todas las cifras, con su margen
El margen es el intervalo de Wilson al 95 %, que funciona bien con muestras chicas y porcentajes cercanos a 0. No descontamos el tamaño del universo, así que queda apenas más ancho de lo necesario.

El titular de 45 % se calcula sobre los 105 enlaces medidos. En las filas de «a dónde lleva el enlace», la base son los 109 sitios anotados, incluidos los 4 que no se pudieron medir."""),
C('''def ordena(t):
    t = t.copy(); t["margen"] = t["desde %"].astype(str) + " a " + t["hasta %"].astype(str) + " %"; t["%"] = t["%"].astype(str) + " %"
    return t[[c for c in t.columns if c not in ("desde %", "hasta %")]]
principales = pd.DataFrame({"la ficha declara un sitio propio": margen(len(propio), len(muestra)),
    "el enlace llega al alojamiento": margen(int(llega.sum()), len(medibles)), "el enlace no llega al alojamiento": margen(int((~llega).sum()), len(medibles))}).T
principales.insert(0, "valor", principales.index); principales.insert(0, "tema", "cifras principales")
todas = ordena(pd.concat([principales, tabla], ignore_index=True))
todas["tema"] = todas.tema.mask(todas.tema.duplicated(), "")
todas.rename(columns={"tema": "Qué medimos", "valor": "Respuesta", "cuántos": "Casos", "de": "De", "margen": "Margen"}).style.hide(axis="index") \\
    .set_properties(**{"text-align": "left", "white-space": "normal"}).set_table_styles([{"selector": "th", "props": "text-align:left"}])'''),
M("""<a id="paso7"></a>
## 7. Límites
- **Representa** a los alojamientos que muestra el buscador de Sernatur. **No representa** a todas las pymes, ni a los alojamientos que no están ahí.
- Un enlace que no llega puede ser un dato antiguo de la ficha: **no significa que el negocio cerró** ni que no tenga otro sitio.
- Cada sitio se abrió una vez, un solo día. Cinco fallas que podían ser pasajeras se probaron de nuevo más tarde, con el mismo resultado; las direcciones que no existen se confirmaron en dos servicios públicos distintos.
- 4 sitios no dejaron entrar a un lector automático. No se insistió y quedan fuera del porcentaje.
- Teléfono, WhatsApp y precio se buscaron solo en la portada: son mínimos.
- Hay cadenas de hoteles en la muestra: no es un estudio solo de negocios chicos.

*It represents lodgings in that directory, not all Chilean small businesses. A failing link may be an outdated listing; it does not mean the business closed. One visit, one day. Includes chain hotels.*"""),
M("""<a id="paso8"></a>
## 8. Cómo se midió y cómo se comprueba
Sorteo simple entre todas las fichas de «Alojamiento turístico». Un programa abrió cada sitio una sola vez, como lo haría un teléfono, con 5 segundos o más entre uno y otro y sin saltar protecciones. Lo dudoso se revisó a mano en su captura.

*A program opened each website once, as a phone would, at least 5 seconds apart and without bypassing protections. Doubtful results were checked by hand.*

**Privacidad.** Las filas no llevan nombre, dirección web, comuna, región ni tipo de alojamiento, y ninguna combinación de columnas se repite en menos de 4 filas. La celda siguiente lo comprueba, junto con que las tablas calcen entre sí."""),
C('''assert len(muestra) == 249 and len(sitios) == cuenta(destino, "llega al alojamiento") == int(llega.sum())
assert len(propio) == cuenta("enlace en la ficha", "sitio propio") == resumen[resumen.tema == destino].cuantos.sum()
assert sum(casos.values()) == len(medibles)
assert muestra.value_counts().min() >= 4 and sitios.value_counts().min() >= 4
print("Todo calza. Mínimo de repeticiones:", muestra.value_counts().min(), "y", sitios.value_counts().min())'''),
M(f"""<a id="paso9"></a>
## 9. Cómo citarlo
> Estudio Alero (2026). *¿A dónde llevan los enlaces del buscador oficial de alojamientos de Chile?* Piloto, versión 0.1. {CODIGO}

Dataset y textos: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es), se pueden usar citando la fuente. Código: MIT. El código, los CSV y el historial de cambios están en [GitHub]({CODIGO}).

Fuente de las fichas: buscador público de servicios turísticos de Sernatur. Este trabajo no es de Sernatur ni cuenta con su respaldo.

¿Viste un error? Escríbenos a hola@estudioalero.com."""),
])
nb.metadata.update(kernelspec={"name": "python3", "display_name": "Python 3", "language": "python"}, language_info={"name": "python"})
for i, c in enumerate(nb.cells): c["id"] = f"celda-{i:02d}"
NotebookClient(nb, timeout=180, resources={"metadata": {"path": str(RAIZ)}}).execute()
for c in nb.cells:
    if c.cell_type == "code": c.metadata.pop("execution", None)
nf.write(nb, RAIZ / "enlaces-alojamientos-chile.ipynb")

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
