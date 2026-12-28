# ¿A dónde llevan los enlaces del buscador oficial de alojamientos?

![Cada ventana es un enlace medido: 132 llegan al alojamiento y 93 no; tres de ellos abrían un casino en línea](images/github-1280x640.jpg)

**De cada 10 enlaces que medimos, 4 no llegan al alojamiento (93 de 225). Tres abrían un casino en línea.**

Versión 1.0. Medido el 22 de diciembre de 2026.

Sacamos al azar 500 de las 8.826 fichas de alojamiento del [buscador de Sernatur](https://serviciosturisticos.sernatur.cl/) y abrimos, como lo haría un teléfono, cada sitio propio que declaran. De 225 enlaces que se pudieron medir, **132 llegan y 93 no: 41 %**, con un margen de 35 a 48 %.

*We drew 500 random lodging listings out of 8,826 in the directory of Chile's national tourism service and opened each declared website. Of the 225 links we could measure, 132 reach the lodging and 93 do not: 41% (95% CI 35 to 48%).*

**Límites:** habla de los alojamientos de ese buscador, no de todas las pymes. Un enlace que no llega puede ser un dato antiguo de la ficha: no significa que el negocio cerró. Un solo día. Incluye cadenas de hoteles.

**Dos tandas:** primero medimos 250 fichas (piloto) y, después de ver ese resultado, decidimos ampliar con otras 250 del mismo sorteo y con el mismo criterio. No llegaron 47 de 106 enlaces en la primera y 46 de 119 en la segunda. Los tres casinos salieron en la primera; por eso no damos un porcentaje de casinos para todo el registro.

*Two batches: a 250-listing pilot and, after seeing its result, 250 more from the same draw. All three casinos were in the first batch, so we give no overall casino rate.*

**El estudio contado en simple:** https://estudioalero.com/estudios/enlaces-alojamientos-2026/

**[Cómo lo hicimos, paso a paso, en Kaggle](https://www.kaggle.com/code/estudioalero/enlaces-que-no-llegan)** (notebook con el código). Las tablas también están como [dataset en Kaggle](https://www.kaggle.com/datasets/estudioalero/alojamientos-chile-enlaces).

## Qué hay aquí
| Archivo | Qué es |
|---|---|
| [`enlaces-alojamientos-chile.ipynb`](enlaces-alojamientos-chile.ipynb) | El notebook, con todos los gráficos y cifras |
| `data/muestra.csv` | Una fila por ficha sorteada (500), en orden al azar |
| `data/sitios_que_llegan.csv` | Una fila por sitio que llega (132). No se puede unir con la otra tabla, a propósito |
| `data/resumen.csv` | Los totales |
| `src/build.py` | Vuelve a correr el notebook y a dibujar las imágenes desde `data/` |
| `images/` | La portada, en las medidas de cada red |

## Columnas
**`muestra.csv`**

| Columna | Valores |
|---|---|
| `tanda` | `1` (piloto); `2` (ampliación); `reservada` (tapada para no identificar) |
| `registro` | `vigente`; `no vigente o sin dato`; `reservado` (tapado para no identificar) |
| `enlace` | `sitio propio`; `ninguno`; `otro` (red social, directorio o dirección mal escrita) |
| `resultado` | `llega al alojamiento`; `no abre`; `abre otra cosa` (casino, dirección en venta, página vacía o en mantención, otra página ajena); `no se pudo medir`; `no aplica` |

**`sitios_que_llegan.csv`**: `si`, `no` o `reservado`

| Columna | Qué dice |
|---|---|
| `telefono_o_whatsapp_en_un_toque` | La portada tiene un enlace para llamar o escribir por WhatsApp |
| `precio_en_portada` | La portada muestra algún precio |
| `se_adapta_al_telefono` | Se lee a 390 px de ancho sin moverse de lado |

**`resumen.csv`**: `tema`, `valor`, `cuantos` (casos) y `de` (sobre cuántos).

## Versiones
| Versión | Qué cambió |
|---|---|
| `v1.0` | 500 fichas en dos tandas. Se agrega la columna `tanda` y el resultado «abre otra página ajena» |
| `v1.0.1` | Mismos datos. La leyenda de la imagen ahora separa 132, 90 y 3, que suman los 225 enlaces |
| `v1.0.2` | Mismos datos. Se agrega el enlace a la página del estudio |
| `v0.1-piloto` | 249 fichas. Faltaba una que no había abierto y que se recuperó después: 47 de 105, y ahora 47 de 106 |

## Rehacerlo
```
pip install -r requirements.txt
python src/build.py
```

La imagen se dibuja desde los totales: cada ventana es un enlace. El lugar que ocupa cada una es al azar y no significa nada.
