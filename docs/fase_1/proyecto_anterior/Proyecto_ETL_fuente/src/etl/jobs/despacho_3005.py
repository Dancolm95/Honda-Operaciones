import io
import os
import pandas as pd
import sys
import numpy as np
import psycopg2
import logging
from chardet import detect
from tqdm import tqdm
import os
from datetime import datetime
# Agregar la raíz del proyecto al PATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 3))))
from config.settings import obtener_conexion_postgresql  # Asegúrate de que esta función esté definida correctamente
from src.etl.functions.lt3005 import calcular_fecha_entrega
from config.logging_config import configurar_logging
from src.etl.functions.calendario import calendario
from src.etl.functions.cargar_datos import cargar_datos

configurar_logging('log_etl_despacho_3005.txt')
    
def limpiar_transformar_datos(df, engine):
    """Limpia y transforma los datos del DataFrame."""
    df = df.copy()
    
    try:
        # Asegurar codificación UTF-8 en todos los valores
        for col in tqdm(df.columns, desc="Limpiando y transformando columnas"):
            df[col] = df[col].apply(lambda x: str(x).encode('utf-8', 'replace').decode('utf-8') if pd.notnull(x) else x)
        logging.info("Codificación UTF-8 asegurada en todas las columnas.")

        # 1. Eliminar registros nulos o vacíos en la columna FCREACION
        df = df.dropna(subset=['FCREACION'])
        df = df[df['FCREACION'].astype(str).str.strip() != '']

        # 2. Corregir nombres en la columna VIA
        df['VIA'] = df['VIA'].replace({
            '.*timo \\(exp.\\)': 'Maritimo (exp.)',
            '.*reo \\(exp.\\)': 'Aereo (exp.)'
        }, regex=True)

        # 3. Cambiar el tipo de datos de las columnas a DATE
        df['FCREACION'] = pd.to_datetime(df['FCREACION'], format='%d/%m/%Y', errors='coerce')
        df['FECHAFINDEPACKING'] = pd.to_datetime(df['FECHAFINDEPACKING'], format='%d/%m/%Y', errors='coerce')
        df['FFACTURA'] = pd.to_datetime(df['FFACTURA'], format='%d/%m/%Y', errors='coerce')

        # 4. Convertir columnas numéricas y manejar NaN/inf
        df['LINEAS'] = pd.to_numeric(df['LINEAS'], errors='coerce').replace([np.inf, -np.inf], 0).fillna(0)
        df['PACKING'] = pd.to_numeric(df['PACKING'], errors='coerce').replace([np.inf, -np.inf], 0).fillna(0)
        df['PICKING'] = pd.to_numeric(df['PICKING'], errors='coerce').replace([np.inf, -np.inf], 0).fillna(0)
        df['LEADTOTALTIME'] = pd.to_numeric(df['LEADTOTALTIME'], errors='coerce').replace([np.inf, -np.inf], 0).fillna(0)
        df['TIEMPOOPERATIVOREAL'] = pd.to_numeric(df['TIEMPOOPERATIVOREAL'], errors='coerce').replace([np.inf, -np.inf], 0).fillna(0)
        df['ALMACENAJE'] = pd.to_numeric(df['ALMACENAJE'], errors='coerce').replace([np.inf, -np.inf], 0).fillna(0)

        # Convertir a enteros
        df['LINEAS'] = df['LINEAS'].astype(int)
        df['TIEMPOOPERATIVOREAL'] = df['TIEMPOOPERATIVOREAL'].astype(int)
        df['LEADTOTALTIME'] = df['LEADTOTALTIME'].astype(int)
        df['ALMACENAJE'] = df['ALMACENAJE'].astype(int)

        df['STATUSPICKING'] = (
            (df['LINEAS'].astype(int) * df['PICKING'].astype(int) / 100).astype(int).astype(str)
            + ' de ' +
            df['LINEAS'].astype(int).astype(str)
        )

        df['STATUSPACKING'] = (
            (df['LINEAS'].astype(int) * df['PACKING'].astype(int) / 100).astype(int).astype(str)
            + ' de ' +
            df['LINEAS'].astype(int).astype(str)
        )

        # Resto del código sin cambios
        df['NUM_PICKING'] = df['STATUSPICKING'].str.extract(r'(\d+)').astype(float)
        df['NUM_PACKING'] = df['STATUSPACKING'].str.extract(r'(\d+)').astype(float)
        df['LINEASPENDIENTESPICKING'] = df['LINEAS'].astype(int) - df['NUM_PICKING'].fillna(0).astype(int)
        df['LINEASPENDIENTESPACKING'] = df['LINEAS'].astype(int) - df['NUM_PACKING'].fillna(0).astype(int)
        df = df.drop(columns=['NUM_PICKING', 'NUM_PACKING'])


                
        df_calendario = calendario(engine)
        df['_FECHAENTREGA'] = df.apply(
            lambda row: calcular_fecha_entrega(
                row['FCREACION'],
                row['VIA'],
                row['LINEAS'],
                df_calendario
            ) if pd.notnull(row["FCREACION"]) else None,
            axis=1
        )

        fecha_actual = pd.to_datetime(datetime.now().date())
        condiciones = [
            df['_FECHAENTREGA'] < df['FECHAFINDEPACKING'],
            (df['_FECHAENTREGA'] < fecha_actual) & (df['PACKING'] / 100.00 < 1.00),
            (df['_FECHAENTREGA'] == fecha_actual) & (df['PACKING'] / 100.00 < 1.00),
            (df['_FECHAENTREGA'] > df['FCREACION']) & (df['PACKING'] / 100.00 < 1.00),
            df['FECHAFINDEPACKING'].isna() & (df['PACKING'] / 100.00 == 1.00),
            (df['_FECHAENTREGA'] >= df['FECHAFINDEPACKING']) & (df['PACKING'] / 100.00 == 1.00)
        ]
        df["FLGP"] = np.select(
            condlist=condiciones,
            choicelist=['NG', 'NG', 'PT', 'PT', 'OK', 'OK'],
            default="ERROR"
        )
        df = df.drop(columns=["_FECHAENTREGA"])
        
        df['FECHAENTREGA'] = df.apply(
            lambda row: calcular_fecha_entrega(
                row['FCREACION'],
                row['VIA'],
                row['LINEAS'],
                df_calendario
            ) if pd.notnull(row["FCREACION"]) else None,
            axis=1
        )

        output_dir = os.path.join('data', 'processed')
        os.makedirs(output_dir, exist_ok=True)
        df.to_csv(os.path.join(output_dir, 'despacho3005_limpio.csv'), index=False, encoding='utf-8')
        logging.info("DataFrame limpio guardado exitosamente.")
        return df

    except Exception as e:
        logging.error(f"Error durante la limpieza y transformación: {e}")
        return None
    
def insertar_datos(df, engine):
    """Inserta datos desde un DataFrame usando COPY."""
    tabla_destino = 'tbl_despacho_3005'
    tabla_log = 'tbl_log'

    if df.empty:
        logging.warning("El DataFrame está vacío. No se insertaron datos.")
        return

    try:
        # Verificar columnas
        columnas_esperadas = [
            'FCREACION','DT','CLIENTE','VIA','LINEAS','STATUSPICKING','PICKING','ESTADO',
            'STATUSPACKING','PACKING','ESTADO2','LTIME','TIEMPOOPERATIVOREAL','FECHAFINDEPACKING',
            'FACTURA','FFACTURA','REFERENCIA','TOTALF','DESPACHOHONDA','ETDCALLAO','ETAPLAN','ETAGENPO',
            'LEADTOTALTIME','BLOAWB','ALMACENAJE','DUA','LINEASPENDIENTESPICKING','LINEASPENDIENTESPACKING',
            'FLGP','FECHAENTREGA'
        ]
        if not all(col in df.columns for col in columnas_esperadas):
            logging.error("El DataFrame no tiene las columnas esperadas.")
            return

        # Borrar mes actual
        delete_query = f"""
        DELETE FROM {tabla_destino}
        WHERE EXTRACT(YEAR FROM fcreacion) = EXTRACT(YEAR FROM CURRENT_DATE)
        AND EXTRACT(MONTH FROM fcreacion) = EXTRACT(MONTH FROM CURRENT_DATE);
        """
        try:
            with engine.connect() as conn:
                # Acceder al cursor a través de la propiedad `connection`
                cursor = conn.connection.cursor()
                cursor.execute(delete_query)
                conn.connection.commit()  # Confirmar la transacción
                logging.info("Mes en curso borrado correctamente.")
        except Exception as e:
            logging.error(f"Error al borrar el mes en curso: {e}") 
                
        # Obtener transportes 
        pendientes_query = f"""
        SELECT dt
        FROM tbl_despacho_3005
        """
        with engine.connect() as conn:
           pendientes_existentes = pd.read_sql(pendientes_query, conn)
           pendientes_existentes['dt'] = pd.read_sql(pendientes_query, conn)['dt'].tolist()
        
        # Filtrar registros nuevos
        df_nuevos = df[~df['DT'].isin(pendientes_existentes['dt'])]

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

        df = cargar_datos('data\\raw\\templates\\exportacion.csv')
        if df is not None:
             df = limpiar_transformar_datos(df,engine)
             if df is not None:
                 insertar_datos(df, engine)
                 logging.info("Ejecución del ETL completada con éxito.")
    except Exception as e:
        logging.error(f"Error inesperado en la ejecución del ETL: {e}")
        
         
if __name__ == "__main__":
    main()