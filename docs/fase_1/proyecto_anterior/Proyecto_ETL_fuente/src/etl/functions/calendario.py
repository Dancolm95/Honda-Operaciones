import logging
import pandas as pd
import os
import sys
from sqlalchemy import create_engine

# Agregar la raíz del proyecto al PATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 3))))
from config.settings import obtener_conexion_postgresql  # Asegúrate de que esta función esté definida correctamente


# Configuración básica del logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def calendario(engine):
    """Lee datos desde la tabla tbl_calendario y los devuelve en un DataFrame."""
    try:
        # Consulta SQL para obtener los datos
        query = "SELECT * FROM tbl_calendario"

        # Leer los datos en un DataFrame usando el engine de SQLAlchemy
        df = pd.read_sql(query, engine)

        return df

    except Exception as e:
        logging.error(f"Error al leer datos desde la base de datos: {e}")
        return pd.DataFrame()  # Retorna un DataFrame vacío en caso de error




