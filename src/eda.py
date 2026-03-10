
"""
Proyecto EDA - Campaña de marketing bancario

"""


import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

RAW_BANK_FILE = "data/raw/bank-additional.csv"
RAW_CUSTOMER_FILE = "data/raw/customer-details.xlsx"
PROCESSED_BANK_FILE = "data/processed/bank_additional_clean.csv"
PROCESSED_CUSTOMER_FILE = "data/processed/customer_details_clean.csv"
PROCESSED_MASTER_FILE = "data/processed/bank_customer_merged.csv"
TABLES_DIR = "tables/"
PLOTS_DIR = "plots/"


# Guardamos columnas en listas para no repetir nombres muchas vecesy hacer el código mas claro y más facil de mantener
NUMERIC_COMMA_COLUMNS = ["cons.price.idx", "cons.conf.idx", "euribor3m"]
BANK_NUMERIC_COLUMNS = [
    "age", "default", "housing", "loan", "duration", "campaign", "pdays",
    "previous", "emp.var.rate", "cons.price.idx", "cons.conf.idx",
    "euribor3m", "nr.employed"
]
BANK_TEXT_COLUMNS = ["job", "marital", "education", "contact", "poutcome", "y"]
CUSTOMER_NUMERIC_COLUMNS = ["Income", "Kidhome", "Teenhome", "NumWebVisitsMonth"]

# FUNCIONES
def save_table(df, filename):
    """
    Guarda una tabla como CSV
    """
    df.to_csv(TABLES_DIR + filename, index=True, float_format="%.2f") #2 decimales

def add_plot_title(ax, title, xlabel="", ylabel=""):
    """
    Funciónpara dar formato a los gráficos
    """
    ax.set_title(title, fontsize=12, pad=12)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)

def age_segment(age):
    """
    Clasifica la edad en grupos sencillos para un más facil analisis
    """
    if pd.isna(age):
        return "unknown" #valor desconocido
    elif age <= 30:
        return "18-30"
    elif age <= 45:
        return "31-45"
    elif age <= 60:
        return "46-60"
    else:
        return "+60"


# CARGA DE DATOS

def load_data():
    """
    Carga los ficheros del proyecto
    """
    bank = pd.read_csv(RAW_BANK_FILE)
    customers_1 = pd.read_excel(RAW_CUSTOMER_FILE, sheet_name=0)
    customers_2 = pd.read_excel(RAW_CUSTOMER_FILE, sheet_name=1)
    customers_3 = pd.read_excel(RAW_CUSTOMER_FILE, sheet_name=2)
    # Unimos las 3 hojas del Excel en un DataFrame 
    customers = pd.concat([customers_1, customers_2, customers_3], ignore_index=True)
    return bank, customers


# REVISIÓN DE CALIDAD DE DATOS
def review_bank_data(bank):
    """
    Aquí revisamos el estado inicial del dataset: tamaño, nulos, duplicados.
    """

    print("REVISIÓN DATASET BANCARIO")

    print("Dimensiones:", bank.shape)
    print("\nTipos de datos:")
    print(bank.dtypes)

    print("\nValores nulos por columna:")
    print(bank.isnull().sum())

    print("\nNúmero de filas duplicadas:", bank.duplicated().sum())


def review_customer_data(customers):
    """
    Revisión del dataset de clientes
    """
    print("REVISIÓN DATASET CLIENTES")


    print("Dimensiones:", customers.shape)
    print("\nTipos de datos:")
    print(customers.dtypes)

    print("\nValores nulos por columna:")
    print(customers.isnull().sum())

    print("\nNúmero de filas duplicadas:", customers.duplicated().sum())

    print("\nNúmero de valores negativos por columna:")
    print((customers[CUSTOMER_NUMERIC_COLUMNS] < 0).sum())


# LIMPIEZA DEL DATASET BANCARIO

def clean_bank_dataset(bank):
    """
    Limpieza y transformación del dataset bancario. corregimos tipos,  nulos, normalizamos texto y creamos algunas columnas
    """
    bank = bank.copy()

    # Renombramos una posible columna índice si existe, me salió la priemra vez que ejecute el codigo.
    if "Unnamed: 0" in bank.columns:
        bank = bank.rename(columns={"Unnamed: 0": "row_id"})

    # Eliminamos duplicados completos para no repetir registros en el análisis.
    bank = bank.drop_duplicates()

    # Normalizamos texto en columnas no numericas
    for column in BANK_TEXT_COLUMNS:
        if column in bank.columns:
            bank[column] = bank[column].astype("string").str.strip().str.lower()

    # Algunas columnas pueden venir con coma decimal y las  vamos a pasar a punto para poder convertirlas a formato numérico
    for column in NUMERIC_COMMA_COLUMNS:
        if column in bank.columns:
            bank[column] = bank[column].astype(str).str.replace(",", ".", regex=False)

    # Vamos a convertir las columnas numéricas a tipo numérico
    for column in BANK_NUMERIC_COLUMNS:
        if column in bank.columns:
            bank[column] = pd.to_numeric(bank[column], errors="coerce")


    # Convertimos la variable bjetivo a formato binario para calculos que haremos posteriormente
    bank["y_binary"] = bank["y"].map({"yes": 1, "no": 0})

    #Tratamos nulos en columnas binarias
    nullable_binary_columns = ["default", "housing", "loan"]
    for column in nullable_binary_columns:
        if column in bank.columns:
            bank[column] = bank[column].fillna(bank[column].mode().iloc[0])

    # Rellenamos la edad con la mediana
    if "age" in bank.columns:
        bank["age"] = bank["age"].fillna(bank["age"].median())

    # Rellenamos columnas categóricas con desconocido
    for column in ["job", "marital", "education", "contact", "poutcome"]:
        if column in bank.columns:
            bank[column] = bank[column].fillna("desconocido")

    # Rellenamos columnas numéricas con su mediana
    for column in ["duration", "campaign", "pdays", "previous",
                   "emp.var.rate", "cons.price.idx", "cons.conf.idx",
                   "euribor3m", "nr.employed"]:
        if column in bank.columns:
            bank[column] = bank[column].fillna(bank[column].median())

    # Creamos una segmentacion por edad
    bank["client_segment_age"] = bank["age"].apply(age_segment)

    return bank


# LIMPIEZA DEL DATASET DE CLIENTES

def clean_customer_dataset(customers):
    """
    Limpieza y transformación del dataset de clientes. Reviso tipos, duplicados, nulos y posibles valores sin sentido.
    """
    customers = customers.copy()

     # Eliminamos columna índice si existe
    if "Unnamed: 0" in customers.columns:
        customers = customers.drop(columns=["Unnamed: 0"])


    # Renombramos ID para poder mergear con el dataset bancario
    if "ID" in customers.columns:
        customers = customers.rename(columns={"ID": "id_"})

    # Si falta el identificador, ese registro no sirve para el merge
    if "id_" in customers.columns:
        customers = customers.dropna(subset=["id_"])

    # Eliminamos duplicados completos
    customers = customers.drop_duplicates()

    #Convertimos a numérico las columnas que lo deben ser
    for column in CUSTOMER_NUMERIC_COLUMNS:
        if column in customers.columns:
            customers[column] = pd.to_numeric(customers[column], errors="coerce")


    # Si hubiera valores negativos en variables donde no tienen sentido se sustituyen por NaN para tratarlos como dato no valido.
    for column in CUSTOMER_NUMERIC_COLUMNS:
        if column in customers.columns:
            customers.loc[customers[column] < 0, column] = np.nan

    # Rellenamos nulos numéricos con la mediana
    for column in CUSTOMER_NUMERIC_COLUMNS:
        if column in customers.columns:
            customers[column] = customers[column].fillna(customers[column].median())


    # Creamos una columna sencilla con el total de hijos en cada casa
    customers["household_children"] = customers["Kidhome"] + customers["Teenhome"]

    return customers


# MERGE DE DATASETS (MERGE POR ID)

def build_dataset(bank, customers):
    """
    Unimos ambos datasets mediante el identificador del cliente
    """
    master = bank.merge(
        customers[
            [  "id_", "Income", "Kidhome", "Teenhome", "NumWebVisitsMonth", "household_children"
            ]
        ],
        on="id_",
        how="left"
    )
    return master



# ANÁLISIS DESCRIPTIVO
def descriptive_analysis(master):
    """
    Genera tablas de resumen del análisis
    """
    summary = {}

    # Resumen estadístico de variables numéricas
    numeric_vars = ["age", "duration", "campaign", "previous", "Income", "NumWebVisitsMonth"]
    numeric_summary = master[numeric_vars].describe().T
    numeric_summary["median"] = master[numeric_vars].median()
    numeric_summary = numeric_summary.round(2) #redondeo porque salian muchos decimales
    summary["numeric_summary"] = numeric_summary

    # Tasa de conversión por profesion
    conversion_by_job = (
        master.groupby("job")["y_binary"]
        .agg(["mean", "count"])
        .sort_values("mean", ascending=False)
        .rename(columns={"mean": "conversion_rate", "count": "n"})
        .reset_index()
    )
    summary["conversion_by_job"] = conversion_by_job

    # Tasa de conversión por tipo de contacto
    conversion_by_contact = (
        master.groupby("contact")["y_binary"]
        .agg(["mean", "count"])
        .sort_values("mean", ascending=False)
        .rename(columns={"mean": "conversion_rate", "count": "n"})
        .reset_index()
    )
    summary["conversion_by_contact"] = conversion_by_contact

    # Tasa de conversion por resultado de campaña anterior
    conversion_by_poutcome = (
        master.groupby("poutcome")["y_binary"]
        .agg(["mean", "count"])
        .sort_values("mean", ascending=False)
        .rename(columns={"mean": "conversion_rate", "count": "n"})
        .reset_index()
    )
    summary["conversion_by_poutcome"] = conversion_by_poutcome

    # Tasa de conversión por housing/loan
    conversion_by_loan_housing = (
        master.groupby(["housing", "loan"])["y_binary"]
        .agg(["mean", "count"])
        .rename(columns={"mean": "conversion_rate", "count": "n"})
        .reset_index()
    )
    summary["conversion_by_loan_housing"] = conversion_by_loan_housing
    # Correlación entre conversión y tener housing/loan
    corr_data = pd.DataFrame()
    corr_data["y_binary"] = pd.to_numeric(master["y_binary"], errors="coerce")
    corr_data["housing_corr"] = pd.to_numeric(master["housing"], errors="coerce")
    corr_data["loan_corr"] = pd.to_numeric(master["loan"], errors="coerce")

    correlation_loan_housing = corr_data.corr()
    summary["correlation_loan_housing"] = correlation_loan_housing

    # Tasa de conversión por segmento de edad: n: num total de personas en ese grupo de edad. conversionrate: porcentaje de esas personas que suscribieron el producto
    conversion_by_age_segment = (
        master.groupby("client_segment_age")["y_binary"]
        .agg(["mean", "count"])
        .rename(columns={"mean": "conversion_rate", "count": "n"})
        .reset_index()
    )
    summary["conversion_by_age_segment"] = conversion_by_age_segment
    return summary


# GRAFICOS/PLOTS

def create_visualizations(master):
    """
    Genera los gráficos principales del proyecto.
    """
    plt.style.use("default")

    # 1. Histograma de edad
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(master["age"].dropna(), bins=30)
    add_plot_title(ax, "Distribución de la edad de los clientes", "Edad", "Frecuencia")
    fig.tight_layout()
    fig.savefig(PLOTS_DIR + "01_distribucion_edad.png", dpi=200)
    plt.close(fig)

    # 2. Conversinn por tipo de contacto
    contact_rate = (
        master.groupby("contact")["y_binary"]
        .mean()
        .sort_values(ascending=False)
        .mul(100)
        .reset_index(name="conversion_pct")
    )

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(contact_rate["contact"].astype(str), contact_rate["conversion_pct"])
    add_plot_title(ax, "Tasa de suscripción por método de contacto", "Método de contacto", "% de suscripción")
    fig.tight_layout()
    fig.savefig(PLOTS_DIR + "02_conversion_contacto.png", dpi=200)
    plt.close(fig)

    # 3.Conversión por resultado de campaña previa
    poutcome_rate = (
        master.groupby("poutcome")["y_binary"]
        .mean()
        .sort_values(ascending=False)
        .mul(100)
        .reset_index(name="conversion_pct")
    )

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(poutcome_rate["poutcome"].astype(str), poutcome_rate["conversion_pct"])
    add_plot_title(ax, "Conversión según resultado de campaña previa", "Resultado previo", "% de suscripción")
    fig.tight_layout()
    fig.savefig(PLOTS_DIR + "03_conversion_poutcome.png", dpi=200)
    plt.close(fig)

    # 4. Boxplot de duración según suscripción
    fig, ax = plt.subplots(figsize=(7, 5))
    duration_no = master.loc[master["y"] == "no", "duration"].dropna()
    duration_yes = master.loc[master["y"] == "yes", "duration"].dropna()
    ax.boxplot([duration_no, duration_yes], labels=["no", "yes"])
    add_plot_title(ax, "Duración de llamada según suscripción", "Suscripción", "Duración (segundos)")
    ax.set_ylim(0, master["duration"].quantile(0.99))
    fig.tight_layout()
    fig.savefig(PLOTS_DIR + "04_boxplot_duration_y.png", dpi=200)
    plt.close(fig)

    # 5. Suscripcion ateniendo a tener prestamos/hipoteca
    combo_rate = (
    master.groupby(["housing", "loan"])["y_binary"]
    .mean()
    .mul(100)
    .reset_index(name="conversion_pct")
    )

    combo_rate["grupo"] = combo_rate.apply(
        lambda x: (
            "Sin hipoteca / Sin préstamo" if x["housing"] == 0 and x["loan"] == 0 else
            "Sin hipoteca / Con préstamo" if x["housing"] == 0 and x["loan"] == 1 else
            "Con hipoteca / Sin préstamo" if x["housing"] == 1 and x["loan"] == 0 else
            "Con hipoteca / Con préstamo"
        ),axis=1)

    fig, ax = plt.subplots(figsize=(8,4))
    ax.bar(combo_rate["grupo"], combo_rate["conversion_pct"])

    add_plot_title(ax, "Tasa de conversión según hipotecas/préstamo", "Préstamos/hipoteca", "% de conversión")
    plt.xticks(rotation=20)
    fig.tight_layout()
    fig.savefig(PLOTS_DIR + "05_conversion_housingloan.png", dpi=200)
    plt.close(fig)

  
     # 6. Numero de suscripciones
    subscription_rate = (
        master.groupby("y")["y_binary"]
        .count()
        .reset_index(name="n")
    )

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(subscription_rate["y"].astype(str), subscription_rate["n"])

    add_plot_title(
        ax, "Resultado global de la campaña", "Suscripción al produco", "Nº clientes")

    fig.tight_layout()
    fig.savefig(PLOTS_DIR + "06_numero_suscripciones.png", dpi=200)
    plt.close(fig)


# ESCRITURA DE RESULTADOS
def write_outputs(bank_clean, customers_clean, master, summary):
    """
    Guarda datasets procesados y tablas
    """
    bank_clean.to_csv(PROCESSED_BANK_FILE, index=False)
    customers_clean.to_csv(PROCESSED_CUSTOMER_FILE, index=False)
    master.to_csv(PROCESSED_MASTER_FILE, index=False)

    for name, table in summary.items():
        save_table(table, f"{name}.csv")




# FUNCIÓN PRINCIPAL
def main():
    """
    Ejecuta todo el flujo del proyecto paso a paso. carga de datos > revision de calidad de los mismos > limpieza del datset >
    > union de datasets > analisis descriptivo > graficos > guardamos los resultados.
    """

    bank_raw, customer_raw = load_data()
    review_bank_data(bank_raw)
    review_customer_data(customer_raw)
    bank_clean = clean_bank_dataset(bank_raw)
    customer_clean = clean_customer_dataset(customer_raw)
    master = build_dataset(bank_clean, customer_clean)
    summary = descriptive_analysis(master)
    create_visualizations(master)
    write_outputs(bank_clean, customer_clean, master, summary)

    print("\n EDA terminado")
    print("Archivo final:", PROCESSED_MASTER_FILE)


if __name__ == "__main__":
    main()