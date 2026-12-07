import io
import os
import pandas as pd
import sys
import logging
from chardet import detect
import os
# Agregar la raíz del proyecto al PATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 3))))
from config.settings import obtener_conexion_postgresql  # Asegúrate de que esta función esté definida correctamente
from config.logging_config import configurar_logging
from src.etl.functions.cargar_datos import cargar_datos

configurar_logging('log_etl_charlas.txt')

def limpiar_transformar_datos(df):    
    
    try:

        df = df.copy()
        
        # Verificar que el DataFrame tenga las columnas correctas
        columnas_esperadas = [
            'FECHA', 'ESTADO'
        ]
        if not all(col in df.columns for col in columnas_esperadas):
            logging.error("El DataFrame no tiene las columnas esperadas.")
            return
        
        # Eliminar filas donde FECHADECREACIONDT es nulo
        df = df[df['FECHA'].notna()]   
            
        # Convertir fechas y horas al formato correcto
        for col in ['FECHA']:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], format='%d/%m/%Y', dayfirst=True, errors='coerce')
                df[col] = df[col].dt.date
        logging.info("Campo FECHA convertido a tipo DATE.")

        # Guardar el DataFrame limpio
        output_dir = os.path.join('data', 'processed')  # Ruta relativa al directorio data\processed
        os.makedirs(output_dir, exist_ok=True)  # Crea la carpeta si no existe
        df.to_csv(os.path.join(output_dir, 'charlas_limpio.csv'), index=False, encoding='utf-8')  # Guardar el archivo CSV        return df
        logging.info("DataFrame limpio guardado exitosamente.")
        return df
    
    except Exception as e:
        logging.error(f"Error durante la limpieza y transformación: {e}")
        return None

def insertar_datos(df, engine):
    """Inserta datos desde un DataFrame usando COPY."""
    tabla_destino = 'tbl_charla_seguridad'
    tabla_log = 'tbl_log'

    if df.empty:
        logging.warning("El DataFrame está vacío. No se insertaron datos.")
        return

    try:
        # Verificar que el DataFrame tenga las columnas correctas
        columnas_esperadas = [
            'FECHA', 'ESTADO'
        ]
        if not all(col in df.columns for col in columnas_esperadas):
            logging.error("El DataFrame no tiene las columnas esperadas.")
            return

        # Leer los valores de fecha existentes en la tabla tbl_charla_seguridad
        fecha_query = f"""SELECT fecha FROM {tabla_destino}"""
        with engine.connect() as conn:
            fechas_existentes = pd.read_sql(fecha_query, conn)['fecha'].tolist()

        # Filtrar los registros duplicados basados en LLAVE
        df_nuevos = df[~df['FECHA'].isin(fechas_existentes)]

        if df_nuevos.empty:
            logging.info("No hay registros nuevos para insertar.")
            return

        logging.info(f"Se insertarán {len(df_nuevos)} registros nuevos.")

        # Convertir el DataFrame a un archivo en memoria (formato CSV)
        output = io.StringIO()
        df_nuevos.to_csv(output, sep=',', index=False, header=False, encoding='utf-8')  # Sin header
        output.seek(0)  # Rebobinar el "archivo" al inicio

        # Obtener la conexión sin usar el contexto "with"
        conn = engine.raw_connection()
        cursor = conn.cursor()

        # Ejecutar la operación COPY
        copy_query = f"""
        COPY {tabla_destino} (
            FECHA, ESTADO
        )
        FROM STDIN WITH CSV;
        """
        cursor.copy_expert(copy_query, output)
        
        logging.info(f"Datos insertados correctamente en la tabla '{tabla_destino}'.")

        # Insertar en la tabla de logs
        insert_log_query = f"""
        INSERT INTO {tabla_log} (tabla_modificada, timestamp_modificacion)
        VALUES ('{tabla_destino}', CURRENT_TIMESTAMP);
        """
        cursor.execute(insert_log_query)
        logging.info(f"Registro insertado en la tabla de log '{tabla_log}' para la tabla '{tabla_destino}'.")

        # Confirmar la transacción
        conn.commit()
        logging.info("Transacción confirmada exitosamente.")       

        # Cerrar el cursor y la conexión manualmente
        cursor.close()
        conn.close()

    except Exception as e:
        logging.error(f"Error inesperado al insertar los datos: {e}")
    
    
def main():
    try:
        logging.info("Inicio de ejecución del script ETL.")
        engine = obtener_conexion_postgresql()
        if engine is None:
            logging.error("No se pudo establecer la conexión a la base de datos.")
            return

        df = cargar_datos('data\\raw\\templates\\charlas.csv')
        if df is not None:
            df = limpiar_transformar_datos(df)
            if df is not None:
                insertar_datos(df, engine)
                logging.info("Ejecución del ETL completada con éxito.")
    except Exception as e:
        logging.error(f"Error inesperado en la ejecución del ETL: {e}")    
        
if __name__ == "__main__":
    main()