import os
import logging
import pandas as pd

def save_to_excel(datos, nombre_feria: str):
    df = pd.DataFrame(datos, columns=["nombre"])
    os.makedirs("output", exist_ok=True)
    filename = f"output/{nombre_feria}.xlsx"
    df.to_excel(filename, index=False, engine="openpyxl")
    logging.info(f"📁 Archivo Excel guardado en {filename}")
