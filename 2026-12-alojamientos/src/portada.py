# La portada y los recuadros: HTML y CSS con la letra y los colores del estudio. Sin estilos (en GitHub) queda el texto en orden.
import base64, re

ESTILO = """
.ea{font-family:"Alero Texto",Arial,sans-serif;line-height:1.4;box-sizing:border-box;max-width:920px;margin:0 0 8px}
.ea *{box-sizing:border-box}
.ea p,.ea td,.ea th{font-family:"Alero Texto",Arial,sans-serif;letter-spacing:0}
.ea-hero{background:#08080a;color:#f3efe8;border-radius:22px;overflow:hidden}
.ea-hero .texto{padding:clamp(24px,6vw,52px) clamp(20px,6vw,52px) 0}
.ea .marca,.ea .pct{font-family:"Alero Ancha",Arial,sans-serif}
.ea-hero .marca{font-family:"Alero Ancha",Arial,sans-serif;font-size:15px;letter-spacing:-.01em;margin:0;color:#f3efe8}
.ea-hero .marca span{font-family:"Alero Texto",Arial,sans-serif;color:#a5a19a;letter-spacing:0;margin-left:10px}
.ea-hero h1{font-family:"Alero Serif",Georgia,serif!important;font-weight:400!important;font-size:clamp(38px,8.2vw,72px)!important;line-height:.98!important;letter-spacing:-.012em;color:#f3efe8!important;margin:clamp(22px,4vw,34px) 0 0!important;padding:0!important;border:0!important;text-wrap:balance}
.ea-hero h1 em{font-family:"Alero Cursiva",Georgia,serif;font-style:normal;color:#a5a19a;display:inline-block}
.ea-hero .bajada{font-size:clamp(16px,2.6vw,20px);line-height:1.42;color:#d8d3ca;margin:20px 0 0;max-width:34em}
.ea-hero .en{font-size:clamp(14px,2vw,16px);color:#a5a19a;margin:10px 0 0;max-width:40em}
.ea-hero img{display:block;width:100%!important;max-width:100%!important;height:auto;margin:clamp(20px,4vw,34px) 0 0!important;border:0}
.ea-hero .pie{background:#17171c;padding:18px clamp(20px,6vw,52px) clamp(26px,5vw,44px)}
.ea-hero .clave{color:#d8d3ca;font-size:15px;margin:0 0 26px;max-width:44em}
.ea-hero .clave b{font-family:"Alero Fuerte",Arial,sans-serif;font-weight:400;color:#f3efe8}
.ea-cifras{display:grid;grid-template-columns:1fr 1fr;gap:24px 18px;border-top:1px solid #3a3a42;padding-top:22px}
.ea-cifras p{margin:0;font-size:14px;line-height:1.35;color:#c4bfb6}
.ea-cifras strong{display:block;font-family:"Alero Ancha",Arial,sans-serif;font-weight:400;font-size:44px;line-height:1;letter-spacing:-.015em;color:#f3efe8;margin-bottom:9px}
.ea-cifras .neon strong{color:#ff5273;text-shadow:0 0 18px rgba(255,45,85,.75)}
@media (min-width:500px){.ea-cifras{grid-template-columns:repeat(4,1fr)}.ea-cifras strong{font-size:clamp(34px,6vw,50px)}}
.ea-tabla{background:#f3efe8;color:#0c0c0e;border-radius:18px;padding:10px clamp(12px,3vw,28px) 22px}
.ea-tabla table{width:100%!important;border-collapse:collapse!important;margin:0!important;border:0!important;font-size:15px!important;table-layout:auto}
.ea-tabla table,.ea-tabla thead,.ea-tabla tbody,.ea-tabla tr,.ea-tabla tr:hover,.ea-tabla td,.ea-tabla th{background:none}
.ea-tabla tr{border:0}
.ea-tabla td,.ea-tabla th{border:0!important;border-bottom:1px solid #dcd6cb!important;padding:9px 6px!important;text-align:left!important;color:#0c0c0e!important;vertical-align:middle!important;white-space:normal!important;font-weight:400!important;max-width:none!important}
.ea-tabla th{color:#55524d!important;font-size:13px!important}
.ea-tabla .grupo td{font-family:"Alero Serif",Georgia,serif;font-size:23px;line-height:1.1;padding:24px 6px 8px!important;border-bottom:1.5px solid #0c0c0e!important}
.ea-tabla .n{white-space:nowrap!important;text-align:right!important}
.ea-tabla .pct{font-family:"Alero Ancha",Arial,sans-serif;font-size:16px}
.ea-tabla .barra{position:relative;display:block;height:6px;min-width:74px;background:#e2dccf;border-radius:3px;margin-top:5px}
.ea-tabla .barra i{position:absolute;top:0;bottom:0;background:#8d8a84;border-radius:3px}
.ea-tabla .barra b{position:absolute;top:-3px;width:12px;height:12px;margin-left:-6px;border-radius:50%;background:#0c0c0e;border:2px solid #f3efe8}
@media (max-width:480px){
.ea-tabla thead{display:none}
.ea-tabla tr{display:grid!important;grid-template-columns:1fr auto auto;border-bottom:1px solid #dcd6cb!important;padding:8px 0}
.ea-tabla td{border:0!important;padding:3px 6px!important}
.ea-tabla td:last-child:not(:first-child){grid-column:1/-1}
.ea-tabla .grupo{display:block!important;border:0!important}
.ea-tabla .grupo td{display:block}
}
.ea-cierre{background:#0c0c0e;color:#f3efe8;border-radius:22px;padding:clamp(24px,6vw,48px)}
.ea-cierre p{overflow-wrap:anywhere;margin:0 0 12px;color:#d8d3ca;font-size:16px;max-width:42em}
.ea-cierre a{color:#f3efe8!important;text-decoration:underline!important}
.ea-cierre .marca{font-family:"Alero Ancha",Arial,sans-serif;font-size:20px;color:#f3efe8;margin:26px 0 0}
"""

def estilos(letras):
    nombres = {"Alero Serif": "AleroSerif", "Alero Cursiva": "AleroCursiva", "Alero Ancha": "AleroAncha", "Alero Texto": "AleroTexto", "Alero Fuerte": "AleroFuerte"}
    fuentes = "".join(f'@font-face{{font-family:"{n}";src:url(data:font/ttf;base64,{base64.b64encode(letras[a]).decode()})}}' for n, a in nombres.items())
    firme = re.sub(r"([a-z-]+:[^;{}]+?)(?:!important)?(?=[;}])", r"\1!important", ESTILO)   # el visor trae sus propios colores de párrafo y tabla
    return f"<style>{fuentes}{firme}</style>"

def portada(casos, fichas, universo, margen, jpg):
    n = sum(casos.values()); fallan = n - casos["llega"]; miles = f"{universo:,}".replace(",", ".")
    con_letra = lambda k: 'cero uno dos tres cuatro cinco seis siete ocho nueve diez'.split()[k].capitalize() if k <= 10 else str(k)
    in_words = lambda k: 'zero one two three four five six seven eight nine ten'.split()[k].capitalize() if k <= 10 else str(k)
    dibujo = (f"Un edificio de noche con {n} ventanas, una por enlace medido: {casos['llega']} con luz, "
              f"{fallan - casos['casino']} apagadas o con una marca y {casos['casino']} con un siete de neón. Letrero: {round(100 * fallan / n)} % de los enlaces no llega.")
    return f"""<div class="ea ea-hero"><div class="texto">
<p class="marca">Estudio Alero <span>Diciembre de 2026</span></p>
<h1>Cuatro de cada diez enlaces del buscador oficial <em>no llegan al alojamiento</em></h1>
<p class="bajada">Abrimos, como lo haría un teléfono, los sitios que declaran {fichas} alojamientos elegidos al azar en el registro turístico de Chile. {con_letra(casos['casino'])} abrían un casino en línea.</p>
<p class="en">Four in ten links in Chile's official lodging directory never reach the lodging. {in_words(casos['casino'])} opened an online casino.</p>
</div><img alt="{dibujo}" src="data:image/jpeg;base64,{base64.b64encode(jpg).decode()}">
<div class="pie"><p class="clave"><b>Cada ventana es un enlace medido.</b> Con luz, llega. Apagada, no abre. Con un cartel, está en venta; tachada, no tiene contenido; con un signo de pregunta, es una página ajena. Con un 7 de neón, abría un casino. El lugar de cada una es al azar.</p>
<div class="ea-cifras">
<p><strong>{fichas}</strong> fichas al azar, de {miles}</p>
<p><strong>{n}</strong> enlaces que se pudieron medir</p>
<p><strong>{fallan}</strong> no llegan: {round(100 * fallan / n)} %, con margen de {margen[0]} a {margen[1]} %</p>
<p class="neon"><strong>{casos['casino']}</strong> de esos {fallan} abrían un casino en línea</p>
</div></div></div>"""

def tabla_html(filas):
    """filas = [(grupo, respuesta, casos, de, %, desde, hasta)]. La barra dibuja el margen; el punto, lo medido."""
    h, antes = [], None
    for g, r, k, n, p, a, b in filas:
        if g != antes: h.append(f'<tr class="grupo"><td colspan="4">{g}</td></tr>'); antes = g
        if "casino" in (g + r).lower():                                      # muy pocos casos: solo el conteo
            h.append(f'<tr><td>{r}</td><td class="n">{k} de {n}</td><td class="n pct"></td><td>Muy pocos casos para un porcentaje</td></tr>'); continue
        h.append(f'<tr><td>{r}</td><td class="n">{k} de {n}</td><td class="n pct">{p} %</td><td>{a} a {b} %<span class="barra"><i style="left:{a}%;width:{b - a}%"></i><b style="left:{p}%"></b></span></td></tr>')
    return f'<div class="ea ea-tabla"><table><thead><tr><th>Respuesta</th><th class="n">Casos</th><th class="n">%</th><th>Margen (95 %)</th></tr></thead><tbody>{"".join(h)}</tbody></table></div>'
