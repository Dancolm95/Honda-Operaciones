import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

# Cargar el archivo .env con la codificación correcta
load_dotenv(encoding="utf-8")

# Obtener las credenciales desde las variables de entorno
host = os.getenv("DB_HOST")
port = os.getenv("DB_PORT", "6543")  # Puerto por defecto de PostgreSQL
user = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")
database = os.getenv("DB_DATABASE")

# Función para obtener la conexión usando SQLAlchemy
def obtener_conexion_postgresql():
    try:
        # Crear el string de conexión para SQLAlchemy usando las variables de entorno
        db_url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{database}"

        # Crear el motor de conexión con SQLAlchemy
        engine = create_engine(db_url)
        
        return engine  # Retornar el objeto engine para su uso posterior
        
    except SQLAlchemyError as e:
        print(f"Error al conectar con la base de datos: {e}")
        return None

