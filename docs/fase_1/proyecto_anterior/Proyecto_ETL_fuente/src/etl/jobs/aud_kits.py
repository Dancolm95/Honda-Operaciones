import io
import os
import pandas as pd
import sys
import logging
from chardet import detect
import os
from tqdm import tqdm
# Agregar la raíz del proyecto al PATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 3))))
from config.settings import obtener_conexion_postgresql  # Asegúrate de que esta función esté definida correctamente
from config.logging_config import configurar_logging
from src.etl.functions.cargar_datos import cargar_datos

configurar_logging('log_etl_aud_kits.txt')

def limpiar_transformar_datos(df):
    pass



def insertar_datos(df,engine): 
    pass








def main():
    try:
        logging.info("Inicio de ejecución del script ETL.")
        engine = obtener_conexion_postgresql()
        if engine is None:
            logging.error("No se pudo establecer la conexión a la base de datos.")
            return

        df = cargar_datos('data\\raw\\templates\\aud_kits.csv')
        # if df is not None:
        #     df = limpiar_transformar_datos(df)
        #     if df is not None:
        #         insertar_datos(df,engine)
        #     logging.info("Ejecución del ETL completada con éxito.")
    except Exception as e:
        logging.error(f"Error inesperado en la ejecución del ETL: {e}")
        
if __name__ == "__main__":
    main()  