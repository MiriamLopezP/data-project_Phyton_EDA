# 📊 Proyecto EDA – Campañas de Marketing Bancario

## Descripción del proyecto

En este proyecto se ha realizado un analisis exploratorio de datos (EDA) sobre un conjunto de datos de campañas de marketing de un banco portugues.

Las campañas estaban basadas en llamadas telefonicas a clientes para ofrecer un deposito a plazo. El objetivo del analisis es intentar entender que factores influyen en que un cliente acepte o no el producto.

Para ello se han usado herramientas vistas:
* Visual Studio Code, Python, Numpy, Pandas, Matplotlib.

---

# Estructura del proyecto

El proyecto esta organizado en varias carpetas

```
Proyecto_EDA_Master

data/
   raw/          -> datos originales del proyecto
   processed/    -> datos despues de la limpieza/transformaciones

src/
   eda.py   -> script principal donde se hace todo el analisis

tables/
   tablas generadas durante el analisis

plots/
   graficos obtenidos en el EDA

README.md
```

---

# Instalacion y requisitos

Este proyecto usa Python 3.9.6 y requiere las siguientes bibliotecas:

pandas

numpy

matplotlib

openpyxl

Las cuales he instalado desde la terminal: python3 -m pip install numpy pandas matplotlib openpyxl

# Datos utilizados

Para este proyecto se han utilizado dos dataset:

El primer dataset (bank-additional.csv) contiene información sobre las campañas de marketing telefónico realizadas por el banco, incluyendo aspectos del cliente (como edad, profesion, etc), variables económicas y el resultado de la campaña.

El segundo dataset (customer-details.xlsx) contiene información demográfica y de comportamiento de ls clientes (como ingresos, estructura de su hogar y actividad en la web del banco, etc)  Este archivo tiene 3 hojas de excel con clientes de diferentes años, que se unieron en un solo dataset para poder trabajar con ellos.

Ambos datasets se integraron mediante el identificador único del cliente para generar un dataset final


# Proceso del analisis

# 1. Limpieza y transformacion de datos

Primero se cargaron los datasets y se revisaron posibles problemas como: valores nulos, duplicados, tipos de datos incorrectos. Tambien se creo una variables nueva para facilitar el analisis segmentadno por grupos de edad.
Despues se unieron los dos datasets mediante el identificador del cliente.

# 2. Analisis descriptivo

Se calcularon estadisticos descriptivos para entender mejor el dataset.
Tambien se analizaron tasas de conversion segun variables como la profesion, tipo de contacto, campañas anteriores,..

# 3. Visualizacion de datos

Se crearon varios graficos para entender mejor los patrones de los datos ya que esto ayuda a ver de forma mas clara las relaciones entre variables


# Informe de resultados

La tasa global de suscripción al producto bancario es aproximadamente del 11%, lo que indica que la mayoría de los contactos realizados en la campaña no terminan en conversión.

La distribución de edad muestra que la mayoría de los clientes se concentran entre 30 y 50 años, mientras que los clientes muy jóvenes y mayores de 60 representan una proporción menor del dataset.

También se observan diferencias en la tasa de conversión según la profesión. Algunas profesiones muestran tasas de suscripción superiores a la media, lo que sugiere que el tipo de ocupación puede influir en el interés por el producto.

El método de contacto influye en la conversión. El contacto por móvil (cellular) presenta una tasa de suscripción mayor que el contacto por teléfono fijo.

Se analizó la tasa de conversión de la campaña según la presencia de hipotecas (housing) y préstamos (loan). Los resultados muestran tasas de conversión muy similares entre los distintos grupos, situándose aproximadamente entre 10.7% y 11.8%. A la vez, la correlación entre la conversión y estas variables muestra valores muy cercanos a cero, lo que indica que no existe una relación importante entre tener préstamos y la probabilidad de suscribirse al producto. Basicamente, la presencia de hipoteca o préstamos no influye demasiado en que se contrate o no el producto.

El resultado de campañas anteriores tiene un impacto importante en la probabilidad de conversión. Los clientes que tuvieron éxito en campañas previas muestran tasas de suscripción mucho más altas que aquellos que no fueron contactados anteriormente o cuyo resultado fue negativo.

El análisis de la duración de la llamada muestra que las llamadas asociadas a suscripciones tienden a ser más largas que aquellas que terminan en rechazo, lo que sugiere que una mayor interacción con el cliente puede aumentar la probabilidad de conversión.

La integración con el dataset de clientes permite incorporar variables adicionales como ingresos, número de hijos o visitas web, que podrían utilizarse en análisis posteriores o en modelos predictivos.


# Próximos pasos
Si el proyecto continuara se podrian hacer algunas mejoras como analizar que variables tienen mayor impacto en la decision del cliente


# Contribuciones
Las contribuciones son bienvenidas


# Autor
-Miriam Lopez
https://github.com/MiriamLopezP