import io
import sys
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

configurar_logging('log_etl_extornos.txt')

def limpiar_transformar_datos(df):    
    
    df = df.copy()
    
    try:
        
        # Verificar que el DataFrame tenga las columnas correctas
        columnas_esperadas = [
            'NORDENTRANS', 'SEGMENTO', 'PARTNUMBER', 'DESCRIPCION',	'CANTIDADRETORNADA', 'ENTREGA',	'CENTRO', 'PEDIDO', 
            'CLIENTE', 'FECHA', 'RESPONSABLE', 'ESTATUSFINAL', 'CATEGORIA',	'OBSERVACION', 'CAUSAPOTENCIAL', 'ACCIONCORRECTIVA',
            'USUARIOSAP', 'ULTIMOINVENTARIO', 'TIPOINVENTARIO', 'RESULTADO', 'ULTIMOEXTORNO', 'FRECUENCIA',	'MES', 'SEMANA'
        ]
        if not all(col in df.columns for col in columnas_esperadas):
            logging.error("El DataFrame no tiene las columnas esperadas.")
            return

        # Convertir fechas y horas al formato correcto
        for col in ['FECHA','ULTIMOINVENTARIO']:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], format='%d/%m/%Y', dayfirst=True, errors='coerce')
                df[col] = df[col].dt.date
        logging.info("Campo FECHA y ULTIMOINVENTARIO convertidos a tipo DATE.")

        # Eliminar el '.0' de las columnas 'ENTREGA' y 'PEDIDO' solo si terminan en '.0'
        for col in ['ENTREGA', 'PEDIDO']:
            if col in df.columns:
                df[col] = df[col].astype(str).str.rstrip('.0')
        logging.info("Columnas ENTREGA y PEDIDO limpiadas de '.0'")               


        # Convertir datos numericos
        df['CANTIDADRETORNADA'] = df['CANTIDADRETORNADA'].astype(int) 

    # Crear columna veces_extornado

        df['CONTEO'] = df.groupby(df['PARTNUMBER']).cumcount()+1

        # Eliminar columnas no necesarias
        df = df.drop(columns=['DESCRIPCION', 'FRECUENCIA', 'MES','SEMANA'])

        # Guardar el DataFrame limpio
        output_dir = os.path.join('data', 'processed')  # Ruta relativa al directorio src\data\processed
        os.makedirs(output_dir, exist_ok=True)  # Crea la carpeta si no existe
        df.to_csv(os.path.join(output_dir, 'extornos_limpio.csv'), index=False, encoding='utf-8')  # Guardar el archivo CSV        return df
        logging.info("DataFrame limpio guardado exitosamente.")
        return df
    
    except Exception as e:
        logging.error(f"Error durante la limpieza y transformación: {e}")
        return None            

def insertar_datos(df, engine):
    """Inserta datos desde un DataFrame usando COPY y actualiza ultimo_extorno."""
    tabla_destino = 'tbl_extornos'
    tabla_log = 'tbl_log'

    if df.empty:
        logging.warning("El DataFrame está vacío. No se insertaron datos.")
        return

    try:
        # Verificar columnas
        columnas_esperadas = [
            'NORDENTRANS', 'SEGMENTO', 'PARTNUMBER', 'CANTIDADRETORNADA', 'ENTREGA', 'CENTRO', 
            'PEDIDO', 'CLIENTE', 'FECHA', 'RESPONSABLE', 'ESTATUSFINAL', 'CATEGORIA', 
            'OBSERVACION', 'CAUSAPOTENCIAL', 'ACCIONCORRECTIVA', 'USUARIOSAP', 
            'ULTIMOINVENTARIO', 'TIPOINVENTARIO', 'RESULTADO', 'ULTIMOEXTORNO', 'CONTEO'
        ]
        if not all(col in df.columns for col in columnas_esperadas):
            logging.error("El DataFrame no tiene las columnas esperadas.")
            return

        # Obtener fechas existentes
        with engine.connect() as conn:
            existentes_query = f"SELECT fecha FROM {tabla_destino};"
            fechas_existentes = pd.read_sql(existentes_query, conn)['fecha'].tolist()

        # Filtrar registros nuevos
        df_nuevos = df[~df['FECHA'].isin(fechas_existentes)]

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

        # Actualizar ultimo_extorno
        update_query = """
        WITH ultima_fecha_anterior AS (
            SELECT
                sku,
                fecha,
                COALESCE(
                    (SELECT MAX(fecha)
                     FROM tbl_extornos t2
                     WHERE t2.sku = t1.sku
                       AND t2.fecha < t1.fecha),
                    fecha
                ) AS ultima_fecha_anterior
            FROM
                tbl_extornos t1
        )
        UPDATE tbl_extornos
        SET ultimo_extorno = ufa.ultima_fecha_anterior
        FROM ultima_fecha_anterior ufa
        WHERE
            tbl_extornos.sku = ufa.sku
            AND tbl_extornos.fecha = ufa.fecha;
        """
        cursor.execute(update_query)
        logging.info("Columna ultimo_extorno actualizada correctamente.")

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

        df = cargar_datos('data\\raw\\templates\\extornos.csv')
        if df is not None:
             df = limpiar_transformar_datos(df)
             if df is not None:
                  insertar_datos(df, engine)
                  logging.info("Ejecución del ETL completada con éxito.")
    except Exception as e:
        logging.error(f"Error inesperado en la ejecución del ETL: {e}")    
        
         
if __name__ == "__main__":
    main()