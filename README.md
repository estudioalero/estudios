# Estudios de Estudio Alero

Medimos cómo aparecen en internet los negocios de Chile. Cada estudio trae su dataset, su notebook y sus límites.

*We measure how Chilean businesses show up online. Every study ships with its dataset, its notebook and its limitations.*

[![Un edificio de noche donde cada ventana es un enlace medido: 58 con luz llegan al alojamiento, 44 están apagadas y 3 tienen neón de casino](2027-01-alojamientos/images/github-1280x640.jpg)](2027-01-alojamientos/)

## Estudios

| Estudio | Qué encontró | Muestra | Estado |
|---|---|---|---|
| [Enlaces de alojamientos turísticos](2027-01-alojamientos/) | 45 % de los enlaces no llega al alojamiento (margen: 36 a 54 %) | 249 fichas al azar de 8.826 | Piloto, `v0.1-piloto` |

## Cómo medimos
- **Muestra al azar** y margen de error a la vista. Si la muestra es chica, se dice.
- Un programa abre cada sitio una sola vez, sin saltar protecciones. Lo dudoso se revisa a mano.
- **Nadie queda identificado:** el dataset no lleva nombres, direcciones web ni ubicación.
- Todas las cifras se rehacen con el notebook. También está en Kaggle: [dataset](https://www.kaggle.com/datasets/estudioalero/alojamientos-chile-enlaces) y [notebook](https://www.kaggle.com/code/estudioalero/a-donde-llevan-los-enlaces). Si corregimos algo, queda en el historial.

## Cómo citar
> Estudio Alero (2026). *¿A dónde llevan los enlaces del buscador oficial de alojamientos de Chile?* Piloto, versión 0.1. https://www.kaggle.com/datasets/estudioalero/alojamientos-chile-enlaces

También sirve el botón «Cite this repository» de GitHub.

## Licencia
Datasets, textos e imágenes: [CC BY 4.0](LICENSE-CC-BY-4.0.txt). Código: [MIT](LICENSE). Las letras incluidas tienen su [propia licencia](2027-01-alojamientos/src/fonts/OFL.txt).

¿Viste un error? Abre un issue o escribe a hola@estudioalero.com.
