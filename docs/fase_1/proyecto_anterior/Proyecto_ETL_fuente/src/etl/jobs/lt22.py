import io
import os
import numpy as np
import pandas as pd
import sys
import logging
from chardet import detect
import os

import psycopg2
from tqdm import tqdm
# Agregar la raíz del proyecto al PATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 3))))
from config.settings import obtener_conexion_postgresql  # Asegúrate de que esta función esté definida correctamente
from config.logging_config import configurar_logging
from src.etl.functions.cargar_datos import cargar_datos

configurar_logging('log_etl_lt22.txt')

def limpiar_transformar_datos(df):
    """Limpia y transforma los datos del DataFrame."""
    
    df = df.copy()
    
    try:
        # Asegurar codificación UTF-8 en todos los valores
        for col in tqdm(df.columns, desc="Limpiando y transformando columnas"):
            df[col] = df[col].apply(lambda x: str(x).encode('utf-8', 'replace').decode('utf-8-sig') if pd.notnull(x) else x)
        logging.info("Codificación UTF-8 asegurada en todas las columnas.")

        df['ALMACENORIGEN'] = df['ALMACENORIGEN'].astype(float).astype(int).astype(str)
        df['ALMACENDESTINO'] = df['ALMACENDESTINO'].astype(float).astype(int).astype(str)

        # Generar la llave combinando columnas
        if 'ALMACENORIGEN' in df.columns and 'ALMACENDESTINO' in df.columns:
            df['LLAVE'] = df['ALMACENORIGEN'].astype(int).astype(str) + df['ALMACENDESTINO'].astype(int).astype(str)
            logging.info("Llave generada con éxito.")
        else:
            logging.error("Las columnas 'ALMACENORIGEN' o 'ALMACENDESTINO' no existen en el DataFrame.")
            return None

        
        # Actualizar el tipo de movimiento según la llave
        condiciones = [
            df['LLAVE'] == '902301',
            df['LLAVE'] == '301916',
            df['LLAVE'] == '902916',
            df['LLAVE'] == '901301',
            df['LLAVE'] == '301301',
            df['LLAVE'] == '301914',
            df['LLAVE'] == '301911',
            df['LLAVE'] == '911301',
            df['LLAVE'] == '916301',
            df['LLAVE'] == '920301',            
            df['LLAVE'] == '916902'
            
        ]
        valores = [
            'ABASTECIMIENTO',
            'PICKING',
            'PICKING',
            'LIBERACION KITS',
            'TRASLADO INTERNO',
            'PICKING KITS',
            'SALIDA POR RESERVA',
            'DEVOLUCION POR RESERVA',
            'EXTORNO',
            'ABASTECIMIENTO POR TRANSFERENCIA',
            'EXTORNO'
        
        ]
        df['TIPOMOVIMIENTO'] = np.select(condiciones, valores, default=None)
        logging.info("Tipo de movimiento actualizado con éxito.")

        # Eliminar columnas innecesarias
        columnas_a_eliminar = [
            'HORADECONF1', 'TIPODESTOCK', 'STOCKESPECIAL', 'CAMPO1', 'CAMPO2', 'CAMPO3',
            'CAMPO4', 'CAMPO5', 'CAMPO6', 'CAMPO7', 'CAMPO8', 'CAMPO9', 'CAMPO10',
            'CAMPO11', 'CAMPO12', 'CAMPO13', 'CAMPO14',
        ]
        columnas_a_eliminar_existentes = [col for col in columnas_a_eliminar if col in df.columns]
        df.drop(columns=columnas_a_eliminar_existentes, inplace=True, errors='ignore')
        logging.info(f"Columnas eliminadas: {', '.join(columnas_a_eliminar_existentes)}.")

        # Convertir fechas y horas al formato correcto
        for col in ['FECHACONFIRMACION', 'FECHACREACION']:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], format='%d/%m/%Y', dayfirst=True, errors='coerce')
                df[col] = df[col].dt.date

        if 'HORADECONFIRMACION' in df.columns:
            df['HORADECONFIRMACION'] = pd.to_datetime(df['HORADECONFIRMACION'], format='%H:%M:%S', errors='coerce').dt.time
        
        # Convertir a float columnas de cantidad
        for col in ['CANTIDADORIGEN', 'CANTIDADDESTINO']:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Limitar longitud de columnas tipo texto
        columnas_varchar = [
            'MATERIAL', 'UBICACIONORIGEN', 'UNIDADDEMEDIDA', 'USUARIOCREACION',
            'USUARIOCONFIRMACION', 'UBICACIONDESTINO', 'LLAVE', 'TIPOMOVIMIENTO'
        ]
        for columna in columnas_varchar:
            if columna in df.columns:
                df[columna] = df[columna].astype(str).str[:100]

        # Eliminar registros con fechas de confirmación nulas
        if 'FECHACONFIRMACION' in df.columns:
            df = df[df['FECHACONFIRMACION'].notnull()]
        logging.info(f"Registros con fecha de confirmación nula eliminados. Quedan {len(df)} registros.")

        # Guardar el DataFrame limpio
        output_dir = os.path.join('data', 'processed')  # Ruta relativa al directorio src\data\processed
        os.makedirs(output_dir, exist_ok=True)  # Crea la carpeta si no existe
        df.to_csv(os.path.join(output_dir, 'lt22_limpio.csv'), index=False, encoding='utf-8')  # Guardar el archivo CSV        return df
        logging.info("DataFrame limpio guardado exitosamente.")
        return df
    
    except Exception as e:
        logging.error(f"Error durante la limpieza y transformación: {e}")
        return None
    
      
def insertar_datos(df, engine):
    """Inserta datos desde un DataFrame usando COPY."""
    tabla_destino = 'tbl_lt22'
    tabla_log = 'tbl_log'

    if df.empty:
        logging.warning("El DataFrame está vacío. No se insertaron datos.")
        return

    try:
        # Verificar columnas
        columnas_esperadas = [
            'NUMEROORDEN', 'POSICIONORDEN','MATERIAL', 'ALMACENORIGEN', 'UBICACIONORIGEN', 
            'CANTIDADORIGEN', 'UNIDADDEMEDIDA', 'USUARIOCREACION', 'USUARIOCONFIRMACION', 
            'FECHACONFIRMACION', 'HORADECONFIRMACION', 'CENTRO','FECHACREACION',
            'ALMACENDESTINO','UBICACIONDESTINO','CANTIDADDESTINO','LLAVE','TIPOMOVIMIENTO'
        ]
        if not all(col in df.columns for col in columnas_esperadas):
            logging.error("El DataFrame no tiene las columnas esperadas.")
            return

        # Eliminar registros del día anterior
        delete_query = """
        DELETE FROM tbl_lt22
        WHERE fecha_confirmacion = CURRENT_DATE - INTERVAL '1 day';
        """
        try:
            with engine.connect() as conn:
                # Acceder al cursor a través de la propiedad `connection`
                cursor = conn.connection.cursor()
                cursor.execute(delete_query)
                conn.connection.commit()  # Confirmar la transacción
                logging.info("Registros del día anterior eliminados.") 
        except Exception as e:
            logging.error(f"Error al borrar registros del dia anterior: {e}") 
           
                 
        # Obtener fechas existentes
        fecha_query = f"""SELECT fecha_confirmacion FROM {tabla_destino}"""
        with engine.connect() as conn:
            fechas_existentes = pd.read_sql(fecha_query, conn)
            fechas_existentes['fecha_confirmacion'] = pd.to_datetime(fechas_existentes['fecha_confirmacion']).dt.date
        
        # Convertir columna del DataFrame a date
        df['FECHACONFIRMACION'] = pd.to_datetime(df['FECHACONFIRMACION']).dt.date
        
        # Filtrar registros nuevos
        df_nuevos = df[~df['FECHACONFIRMACION'].isin(fechas_existentes['fecha_confirmacion'])]

        # Depuración: Imprimir las primeras filas de df_nuevos
        if df_nuevos.empty:
            logging.info("No hay registros nuevos para insertar.")
            return

        logging.info(f"Se insertarán {len(df_nuevos)} registros nuevos.")      
        
        # Insertar nuevos registros
        output = io.StringIO()
        df_nuevos.to_csv(output, sep=',', index=False, header=True, encoding='utf-8')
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

        df = cargar_datos('data\\raw\\templates\\lt22.csv')
        if df is not None:
            df = limpiar_transformar_datos(df)
            if df is not None:
                insertar_datos(df, engine)
                logging.info("Ejecución del ETL completada con éxito.")
    except Exception as e:
        logging.error(f"Error inesperado en la ejecución del ETL: {e}")
        
         
if __name__ == "__main__":
    main()
