# ¿A dónde llevan los enlaces del buscador oficial de alojamientos?

Piloto, versión 0.1. Medido el 22 de diciembre de 2026.

![Cada ventana es un enlace medido: 58 llegan al alojamiento, 44 están apagadas y 3 abren un casino en línea](images/github-1280x640.jpg)

Sacamos al azar 249 de las 8.826 fichas de alojamiento del [buscador de Sernatur](https://serviciosturisticos.sernatur.cl/) y abrimos una vez, como lo haría un teléfono, cada sitio propio que declaran. De 105 enlaces que se pudieron medir, **58 llegan y 47 no: 45 %**, con un margen de 36 a 54 %.

*We drew 249 random lodging listings out of 8,826 in the directory of Chile's national tourism service and opened each declared website once. Of the 105 links we could measure, 58 reach the lodging and 47 do not: 45% (95% CI 36 to 54%).*

**Límites:** habla de los alojamientos de ese buscador, no de todas las pymes. Un enlace que no llega puede ser un dato antiguo de la ficha: no significa que el negocio cerró. Un solo día. Incluye cadenas de hoteles.

**En Kaggle:** [dataset](https://www.kaggle.com/datasets/estudioalero/alojamientos-chile-enlaces) y [notebook](https://www.kaggle.com/code/estudioalero/enlaces-que-no-llegan).

## Qué hay aquí
| Archivo | Qué es |
|---|---|
| [`enlaces-alojamientos-chile.ipynb`](enlaces-alojamientos-chile.ipynb) | El notebook, con todos los gráficos y cifras |
| `kaggle/` | El mismo notebook en un solo archivo, como está publicado en Kaggle |
| `data/muestra.csv` | Una fila por ficha sorteada (249), en orden al azar |
| `data/sitios_que_llegan.csv` | Una fila por sitio que llega (58). No se puede unir con la otra tabla, a propósito |
| `data/resumen.csv` | Los totales |
| `src/build.py` | Vuelve a correr el notebook y a dibujar las imágenes desde `data/` |
| `images/` | La portada, en las medidas de cada red |

## Columnas
**`muestra.csv`**

| Columna | Valores |
|---|---|
| `registro` | `vigente`; `no vigente o sin dato`; `reservado` (tapado para no identificar) |
| `enlace` | `sitio propio`; `ninguno`; `otro` (red social, directorio o dirección mal escrita) |
| `resultado` | `llega al alojamiento`; `no abre`; `abre otra cosa` (casino, dirección en venta, página vacía o en mantención); `no se pudo medir`; `no aplica` |

**`sitios_que_llegan.csv`**: `si`, `no` o `reservado`

| Columna | Qué dice |
|---|---|
| `telefono_o_whatsapp_en_un_toque` | La portada tiene un enlace para llamar o escribir por WhatsApp |
| `precio_en_portada` | La portada muestra algún precio |
| `se_adapta_al_telefono` | Se lee a 390 px de ancho sin moverse de lado |

**`resumen.csv`**: `tema`, `valor`, `cuantos` (casos) y `de` (sobre cuántos).

## Rehacerlo
```
pip install -r requirements.txt
python src/build.py
```

La imagen se dibuja desde los totales: cada ventana es un enlace. El lugar que ocupa cada una es al azar y no significa nada.
