import sys
import io
import os
import logging
import pandas as pd
import psycopg2

# Agregar la raíz del proyecto al PATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 3))))
from config.settings import obtener_conexion_postgresql  # Asegúrate de que esta función esté definida correctamente
from src.etl.functions.lt3005 import calcular_fecha_entrega
from config.logging_config import configurar_logging
from src.etl.functions.calendario import calendario
from src.etl.functions.cargar_datos import cargar_datos

configurar_logging('log_etl_reclamos.txt')

def limpiar_transformar_datos(df):    
    
    df = df.copy()
    
    try:
        
        # Verificar que el DataFrame tenga las columnas correctas
        columnas_esperadas = [
            'SECUENCIA','FECHA CORREO','CLIENTE','PEDIDO','ITEM','DESCRIPCION','CANT','LINEA',
            'DT','FECHA','HORA','PACKING','NOMBRES','CONDICION','RESPONSABLE','CATEGORIA','DETALLE',
            'ESTATUS FINAL','FECHA CIERRE','AÑO','MES','SEMANA','EXCEL'
        ]
        if not all(col in df.columns for col in columnas_esperadas):
            logging.error("El DataFrame no tiene las columnas esperadas.")
            return

        # Convertir la columna FECHA a objetos date
        df['FECHA CORREO'] = pd.to_datetime(df['FECHA CORREO'], format="%d/%m/%Y %H:%M").dt.date    
        logging.info("Campo FECHA CORREO reducido a fecha")

        for col in ['FECHA','FECHA CIERRE']:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], format='%d/%m/%Y', dayfirst=True, errors='coerce')
                df[col] = df[col].dt.date
        logging.info("Campo FECHA y FECHA CIERRE convertidos a tipo DATE.")                   
   

        # Convertir la columna HORA a objetos time
        df['HORA'] = pd.to_datetime(df['HORA'], format="%H:%M:%S").dt.time
        logging.info("Campo HORA convertido a tipo TIME")
    
  
        # Eliminar columnas no necesarias
        df = df.drop(columns=['DESCRIPCION', 'NOMBRES', 'AÑO', 'MES','SEMANA'])
      
        # Guardar el DataFrame limpio
        output_dir = os.path.join('data', 'processed')  # Ruta relativa al directorio src\data\processed
        os.makedirs(output_dir, exist_ok=True)  # Crea la carpeta si no existe
        df.to_csv(os.path.join(output_dir, 'reclamos_limpio.csv'), index=False, encoding='utf-8')  # Guardar el archivo CSV        return df
        logging.info("DataFrame limpio guardado exitosamente.")
        return df
    
    except Exception as e:
        logging.error(f"Error durante la limpieza y transformación: {e}")
        return None    

def insertar_datos(df, engine):
    """Inserta datos desde un DataFrame usando COPY y actualiza ultimo_extorno."""
    tabla_destino = 'tbl_reclamos'
    tabla_log = 'tbl_log'

    try:

        if df.empty:
            logging.warning("El DataFrame está vacío. No se insertaron datos.")
            return

        # Obtener secuencias existentes
        with engine.connect() as conn:
            existentes_query = f"SELECT secuencia FROM {tabla_destino};"
            secuencias_existentes = pd.read_sql(existentes_query, conn)['secuencia'].tolist()

        # Filtrar registros nuevos
        df_nuevos = df[~df['SECUENCIA'].isin(secuencias_existentes)]

        if df_nuevos.empty:
            logging.info("No hay registros nuevos para insertar.")
            return

        logging.info(f"Se insertarán {len(df_nuevos)} registros nuevos.")

        # Insertar nuevos registros usando COPY
        output = io.StringIO()
        df_nuevos.to_csv(output, sep=',', index=False, header=False, encoding='utf-8')
        output.seek(0)

        # Obtener la conexión sin usar el contexto "with"
        conn = engine.raw_connection()
        cursor = conn.cursor()

        copy_query = f"""
        COPY {tabla_destino}
        FROM STDIN WITH CSV HEADER ENCODING 'UTF8';
        """
        cursor.copy_expert(copy_query, output)
        logging.info(f"Datos insertados correctamente en {tabla_destino}.")

        # Registrar en log
        insert_log_query = f"""
        INSERT INTO {tabla_log} (tabla_modificada, timestamp_modificacion)
        VALUES ('{tabla_destino}', CURRENT_TIMESTAMP);
        """
        cursor.execute(insert_log_query)
        logging.info(f"Registro insertado en {tabla_log}.")

        conn.commit()
        cursor.close()
        conn.close()

    except psycopg2.Error as e:
            logging.error(f"Error de PostgreSQL: {e}")
    except Exception as e:
        logging.error(f"Error inesperado: {e}")

def main():
    try:
        logging.info("Inicio de ejecución del script ETL.")
        engine = obtener_conexion_postgresql()
        if engine is None:
            logging.error("No se pudo establecer la conexión a la base de datos.")
            return

        df = cargar_datos('data\\raw\\templates\\reclamos.csv')
        if df is not None:
             df = limpiar_transformar_datos(df)
             if df is not None:
                  insertar_datos(df, engine)
                  logging.info("Ejecución del ETL completada con éxito.")
    except Exception as e:
        logging.error(f"Error inesperado en la ejecución del ETL: {e}")    
        
         
if __name__ == "__main__":
    main()