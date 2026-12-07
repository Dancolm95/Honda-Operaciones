import io
import os
import numpy as np
import pandas as pd
import sys
import logging
from sqlalchemy import create_engine, text  # Importa text
from sqlalchemy.exc import SQLAlchemyError  # Importa SQLAlchemyError
from chardet import detect
import os
# Agregar la raíz del proyecto al PATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 3))))
from config.settings import obtener_conexion_postgresql  # Asegúrate de que esta función esté definida correctamente
from config.logging_config import configurar_logging

configurar_logging('log_etl_indicador_produccion.txt')

def cargar_datos(engine):

    try:
        query = text("SELECT fecha_de_creacion_dt, fecha_cierre_embalaje, total_repuestos "
                     "FROM tbl_despacho_3001 "
                     "WHERE usuario_embalaje LIKE :pattern OR usuario_embalaje IS NULL")
        df = pd.read_sql(query, engine, params={'pattern': 'SPT%'})
        logging.info("Datos cargados correctamente desde tbl_despacho_3001.")
        return df
    except SQLAlchemyError as e:
        logging.error(f"Error de SQLAlchemy al cargar los datos: {e}")
        return None
    except Exception as e:
        logging.error(f"Error inesperado: {e}")
        return None


def limpiar_transformar_datos(df):
    """Limpia y transforma los datos para generar las vistas y cálculos necesarios."""
    try:
        # 1. Crear la vista vTrabajadoPorFecha
        vTrabajadoPorFecha = df.groupby('fecha_cierre_embalaje', as_index=False)['total_repuestos'].sum()
        vTrabajadoPorFecha = vTrabajadoPorFecha.rename(columns={'total_repuestos': 'trabajado_fecha'})

        # 2. Crear la vista vCreadoPorFecha
        vCreadoPorFecha = df.groupby('fecha_de_creacion_dt', as_index=False)['total_repuestos'].sum()
        vCreadoPorFecha = vCreadoPorFecha.rename(columns={'total_repuestos': 'carga_del_dia'})

        # 3. Crear la vista vResumenProductividad
        datos_combinados = pd.concat([
            vCreadoPorFecha.rename(columns={'fecha_de_creacion_dt': 'fecha'}),
            vTrabajadoPorFecha.rename(columns={'fecha_cierre_embalaje': 'fecha'})
        ])
        datos_combinados = datos_combinados.groupby('fecha', as_index=False).sum()


        # Calcular el saldo final y otras métricas
        datos_combinados['saldo_final'] = datos_combinados['carga_del_dia'] - datos_combinados['trabajado_fecha']
        datos_combinados['saldo_final'] = datos_combinados['saldo_final'].cumsum()  # Saldo acumulado
        datos_combinados['apertura'] = datos_combinados['saldo_final'].shift(1, fill_value=0)  # Apertura (saldo del día anterior)
        datos_combinados['saldo_dia'] = datos_combinados['carga_del_dia'] - datos_combinados['trabajado_fecha']
        datos_combinados['indicador'] = np.where((datos_combinados['trabajado_fecha'] > 1700) | (datos_combinados['apertura'] < 1700),1,0)
        
        # Seleccionar y ordenar las columnas finales
        df = datos_combinados[[
            'fecha', 'apertura', 'carga_del_dia', 'trabajado_fecha', 'saldo_dia', 'saldo_final','indicador'
        ]]

        # Guardar el DataFrame limpio
        output_dir = os.path.join('data', 'processed')  # Ruta relativa al directorio src\data\processed
        os.makedirs(output_dir, exist_ok=True)  # Crea la carpeta si no existe
        df.to_csv(os.path.join(output_dir, 'indicador_produccion_limpio.csv'), index=False, encoding='utf-8')  # Guardar el archivo CSV        return df
        logging.info("DataFrame limpio guardado exitosamente.")
        return df

    except Exception as e:
        logging.error(f"Error durante la limpieza y transformación: {e}")
        return None


def insertar_datos(df, engine):
    """Inserta datos desde un DataFrame usando COPY."""
    tabla_destino = 'tbl_indicador_produccion'
    tabla_log = 'tbl_log'

    if df.empty:
        logging.warning("El DataFrame está vacío. No se insertaron datos.")
        return

    try:
        # Verificar que el DataFrame tenga las columnas correctas
        columnas_esperadas = [
            'fecha', 'apertura', 'carga_del_dia', 'trabajado_fecha', 'saldo_dia', 'saldo_final', 'indicador'
        ]
        if not all(col in df.columns for col in columnas_esperadas):
            logging.error("El DataFrame no tiene las columnas esperadas.")
            return

        # Borrar mes actual
        delete_query = f"""
        DELETE FROM {tabla_destino}
        WHERE EXTRACT(YEAR FROM fecha) = EXTRACT(YEAR FROM CURRENT_DATE)
        AND EXTRACT(MONTH FROM fecha) = EXTRACT(MONTH FROM CURRENT_DATE);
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

        # Obtener fechas existentes
        fecha_query = f"""SELECT fecha FROM {tabla_destino}"""
        with engine.connect() as conn:
            fechas_existentes = pd.read_sql(fecha_query, conn)
            fechas_existentes['fecha'] = pd.to_datetime(fechas_existentes['fecha']).dt.date

        # Convertir columna del DataFrame a date
        df['fecha'] = pd.to_datetime(df['fecha']).dt.date

        # Filtrar registros nuevos y crear una copia explícita
        df_nuevos = df[~df['fecha'].isin(fechas_existentes['fecha'])].copy()

        if df_nuevos.empty:
            logging.info("No hay registros nuevos para insertar.")
            return

        logging.info(f"Se insertarán {len(df_nuevos)} registros nuevos.")

        # Convertir columnas a tipo numérico y luego a tipo entero usando .loc
        for col in ['apertura', 'carga_del_dia', 'trabajado_fecha', 'saldo_dia', 'saldo_final']:
            df_nuevos.loc[:, col] = pd.to_numeric(df_nuevos[col], errors='coerce').fillna(0).astype(int)

        # Convertir la columna 'indicador' a tipo entero usando .loc
        df_nuevos.loc[:, 'indicador'] = df_nuevos['indicador'].astype(float).fillna(0).astype(int)

        # Verificar que no haya valores decimales en las columnas
        for col in ['apertura', 'carga_del_dia', 'trabajado_fecha', 'saldo_dia', 'saldo_final', 'indicador']:
            if any(isinstance(x, float) and not x.is_integer() for x in df_nuevos[col]):
                logging.error(f"La columna '{col}' contiene valores decimales no válidos.")
                return

        # Convertir el DataFrame a un archivo en memoria (formato CSV)
        output = io.StringIO()

        # Forzar el formato de enteros al escribir el CSV
        df_nuevos.to_csv(output, sep=',', index=False, header=False, encoding='utf-8', float_format='%.0f')
        output.seek(0)

        # Obtener la conexión y el cursor
        conn = engine.raw_connection()
        cursor = conn.cursor()

        # Ejecutar la operación COPY
        copy_query = f"""
        COPY {tabla_destino} (
            fecha, apertura, carga_del_dia, trabajado_fecha, saldo_dia, saldo_final, indicador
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

        df = cargar_datos(engine)
        if df is not None:
            df = limpiar_transformar_datos(df)
            if df is not None:
             insertar_datos(df,engine)
            logging.info("Ejecución del ETL completada con éxito.")
    except Exception as e:
        logging.error(f"Error inesperado en la ejecución del ETL: {e}")
        
         
if __name__ == "__main__":
    main()  