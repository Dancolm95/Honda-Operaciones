import os
import logging
from chardet import detect
import pandas as pd

def cargar_datos(file_path):
    if not os.path.exists(file_path):
        logging.error(f"El archivo no existe: {file_path}")
        return None
    try:
        with open(file_path, 'rb') as f:
            raw_data = f.read(10000)  # Leer solo una porción del archivo
        encoding_detected = detect(raw_data)['encoding']

        # Cargar el archivo con la codificación detectada
        df = pd.read_csv(
            file_path,
            sep=",",
            header=0,
            encoding=encoding_detected,
            encoding_errors='replace',
            low_memory=False,
        )
        logging.info(f"Datos cargados en el DataFrame con codificación {encoding_detected}.")
        return df
    except Exception as e:
        logging.error(f"Error al cargar los datos: {e}")
        return None