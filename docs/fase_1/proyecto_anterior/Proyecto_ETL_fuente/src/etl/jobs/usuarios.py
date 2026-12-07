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

configurar_logging('log_etl_usuarios.txt')

def limpiar_transformar_datos(df):
    
    df = df.copy()
    
    try:
        # Asegurar codificación UTF-8 en todos los valores
        for col in tqdm(df.columns, desc="Limpiando y transformando columnas"):
            df[col] = df[col].apply(lambda x: str(x).encode('utf-8', 'replace').decode('utf-8') if pd.notnull(x) else x)
        logging.info("Codificación UTF-8 asegurada en todas las columnas.")
        
                            
        # Eliminar filas donde SAP no empieza con 'SPT'
        df = df[df['SAP'].str.startswith('SPT', na=False)]
        logging.info("Filas donde SAP no empieza con 'SPT' eliminadas.")

        # Eliminar filas donde SAP es NULL
        df = df[df['SAP'].notnull()]
        logging.info("Filas donde SAP es NULL eliminadas.")

        #Reordenar Columnas
        columnas_originales = list(df.columns)[:-1]  # Todas menos la última columna
        columnas_reordenadas = columnas_originales + ['NOMBRE_COMPLETO', df.columns[-1]]

        #Generar nombre completo
        if 'NOMBRE' in df.columns and 'APELLIDO' in df.columns:
            df['NOMBRE_COMPLETO'] = df['NOMBRE'].astype(str) + ' ' + df['APELLIDO'].astype(str)
            logging.info("Columna NOMBRE_COMPLETO generada con éxito.")
        else:
            logging.error("Las columnas 'NOMBRE' o 'APELLIDO' no existen en el DataFrame.")
            return None

        # Reordenar las columnas
        df = df[columnas_reordenadas]

        # Guardar el DataFrame limpio
        output_dir = os.path.join('src', 'data', 'processed')  # Ruta relativa al directorio src\data\processed
        os.makedirs(output_dir, exist_ok=True)  # Crea la carpeta si no existe
        df.to_csv(os.path.join(output_dir, 'usuarios_limpio.csv'), index=False, encoding='utf-8')  # Guardar el archivo CSV        return df
        logging.info("DataFrame limpio guardado exitosamente.")
        return df
    
    except Exception as e:
        logging.error(f"Error durante la limpieza y transformación: {e}")
        return None

def insertar_datos(df,engine): 
    """Inserta datos desde un DataFrame usando COPY, evitando duplicados basados en SAP."""
    tabla_destino = 'tbl_usuarios'
    tabla_log = 'tbl_log'

    if df.empty:
        logging.warning("El DataFrame está vacío. No se insertaron datos.")
        return

    try:
        # Verificar que el DataFrame tenga las columnas correctas
        columnas_esperadas = [
            'SAP', 'NOMBRE', 'APELLIDO', 'NOMBRE_COMPLETO', 'RESPONSABLE'
        ]
        if not all(col in df.columns for col in columnas_esperadas):
            logging.error("El DataFrame no tiene las columnas esperadas.")
            return

        # Leer los valores de SAP existentes en la tabla tbl_usuarios
        sap_query = f"""SELECT sap FROM {tabla_destino}"""
        with engine.connect() as conn:
            saps_existentes = pd.read_sql(sap_query, conn)['sap'].tolist()

        # Filtrar los registros duplicados basados en SAP
        df_nuevos = df[~df['SAP'].isin(saps_existentes)]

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
            SAP, NOMBRE, APELLIDO, NOMBRE_COMPLETO, RESPONSABLE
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

        df = cargar_datos('data\\raw\\templates\\usuarios.csv')
        if df is not None:
            df = limpiar_transformar_datos(df)
            if df is not None:
                insertar_datos(df,engine)
            logging.info("Ejecución del ETL completada con éxito.")
    except Exception as e:
        logging.error(f"Error inesperado en la ejecución del ETL: {e}")
        
if __name__ == "__main__":
    main()  