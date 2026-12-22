# Los gráficos: fondo papel, gris para el contexto y rosa solo para lo que no llega. Cada barra lleva su nombre y su número.
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import PathPatch
from matplotlib.path import Path

TEXTO, SUAVE, NEUTRO, NO_LLEGA, FONDO = "#0c0c0e", "#55524d", "#77736d", "#e8174b", "#f3efe8"
A = 5.6   # ancho en pulgadas: a este tamaño la letra se lee también en un teléfono

def letra(cual, cuerpo): return dict(fontproperties=font_manager.FontProperties(family=cual, size=cuerpo))

def hoja(titulo, bajada, alto, fuente):
    """Lienzo con título, bajada y fuente. Devuelve el eje, medido en puntos desde arriba a la izquierda."""
    fig = plt.figure(figsize=(A, alto / 72), dpi=200, facecolor=FONDO)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, A * 72); ax.set_ylim(alto, 0); ax.axis("off")
    ax.text(24, 24, titulo, va="top", color=TEXTO, linespacing=1.02, **letra("Alero Serif", 28))
    y = 24 + 29 * (titulo.count("\n") + 1) + 8
    ax.text(24, y, bajada, va="top", color=SUAVE, linespacing=1.2, **letra("Alero Texto", 14))
    ax.plot([24, A * 72 - 24], [alto - 34, alto - 34], color="#cfc9be", lw=.8)
    ax.text(24, alto - 14, fuente, color=SUAVE, **letra("Alero Texto", 10.5))
    ax.text(A * 72 - 24, alto - 14, "Estudio Alero", ha="right", color=TEXTO, **letra("Alero Ancha", 10.5))
    return fig, ax, y + 17.5 * (bajada.count("\n") + 1) + 16

def barras(filas, titulo, bajada, fuente):
    """filas = [(nombre, cuántos, color)]. Largo proporcional a los casos."""
    paso = 49; lineas = titulo.count("\n") + 1, bajada.count("\n") + 1
    fig, ax, y = hoja(titulo, bajada, 56 + 29 * lineas[0] + 17.5 * lineas[1] + paso * len(filas) + 34, fuente)
    tope = A * 72 - 48 - 50; mayor = max(v for _, v, _ in filas)
    for nombre, v, color in filas:
        ax.text(24, y + 9, nombre, color=TEXTO, **letra("Alero Texto", 15))
        w = tope * v / mayor; r = min(4, w / 2)
        x, x2, a, b = 24, 24 + w, y + 16, y + 34                              # base recta, punta redonda
        ax.add_patch(PathPatch(Path([(x, a), (x2 - r, a), (x2, a), (x2, a + r), (x2, b - r), (x2, b), (x2 - r, b), (x, b), (x, a)],
                                    [1, 2, 3, 3, 2, 3, 3, 2, 79]), fc=color, lw=0))
        ax.text(24 + w + 8, y + 25.5, str(v), va="center", color=TEXTO, **letra("Alero Ancha", 16))
        y += paso
    plt.close(fig); return fig

def margenes(filas, titulo, bajada, fuente):
    """filas = [(nombre, porcentaje, desde, hasta, detalle)]. El punto es lo medido; la línea, el margen del 95 %."""
    paso = 58; lineas = titulo.count("\n") + 1, bajada.count("\n") + 1
    fig, ax, y = hoja(titulo, bajada, 56 + 29 * lineas[0] + 17.5 * lineas[1] + paso * len(filas) + 58, fuente)
    izq, der = 30, A * 72 - 36; X = lambda p: izq + (der - izq) * p / 100
    fin = y + paso * len(filas) + 2
    for p in (0, 25, 50, 75, 100):
        ax.plot([X(p)] * 2, [y + 14, fin], color="#dcd6cb", lw=.8, zorder=0)
        ax.text(X(p), fin + 14, f"{p} %" if p == 100 else str(p), ha="center", color=SUAVE, **letra("Alero Texto", 12.5))
    for nombre, p, a, b, detalle in filas:
        t = ax.text(24, y + 9, nombre, color=TEXTO, **letra("Alero Fuerte", 15)); t.set_bbox(dict(fc=FONDO, lw=0, pad=1.5))
        t = ax.text(A * 72 - 24, y + 9, detalle, ha="right", color=SUAVE, **letra("Alero Texto", 13)); t.set_bbox(dict(fc=FONDO, lw=0, pad=1.5))
        ax.plot([X(a), X(b)], [y + 34] * 2, color="#aaa59c", lw=5, solid_capstyle="round", zorder=2)
        ax.plot(X(p), y + 34, "o", ms=12, mfc=TEXTO, mec=FONDO, mew=1.8, zorder=3)
        ax.text(X(b) + 10, y + 34.5, f"{p} %", va="center", color=TEXTO, **letra("Alero Ancha", 15.5), bbox=dict(fc=FONDO, lw=0, pad=1.5)) if b < 90 else \
            ax.text(X(a) - 10, y + 34.5, f"{p} %", va="center", ha="right", color=TEXTO, **letra("Alero Ancha", 15.5), bbox=dict(fc=FONDO, lw=0, pad=1.5))
        y += paso
    plt.close(fig); return fig
