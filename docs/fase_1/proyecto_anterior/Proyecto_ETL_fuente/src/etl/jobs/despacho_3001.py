import datetime
import io
import os
import numpy as np
import pandas as pd
import sys
import logging
import os
import psycopg2
from tqdm import tqdm

# Agregar la raíz del proyecto al PATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 3))))
from src.etl.functions.calendario import calendario
from config.settings import obtener_conexion_postgresql  
from config.logging_config import configurar_logging
from src.etl.functions.cargar_datos import cargar_datos
from src.etl.functions.lt3001 import calcular_fecha_entrega

configurar_logging('log_etl_despacho_3001.txt')

def limpiar_transformar_datos(df,engine):
  
    
    df = df.copy()
    try:
        # Asegurar codificación UTF-8 en todos los valores
        for col in tqdm(df.columns, desc="Limpiando y transformando columnas"):
            df[col] = df[col].apply(lambda x: str(x).encode('utf-8', 'replace').decode('utf-8') if pd.notnull(x) else x)
        logging.info("Codificación UTF-8 asegurada en todas las columnas.")
        
   
        # Actualizar NOMBREDELTRANSPORTISTA
        df['NOMBREDELTRANSPORTISTA'] = df['NOMBREDELTRANSPORTISTA'].fillna('OTRO')
        
        # Convertir columnas a tipo fecha con el formato correcto
        df['FECHADECREACIONDT'] = pd.to_datetime(df['FECHADECREACIONDT'], format='%d/%m/%Y', errors='coerce').dt.date
        df['FECHAASIGNADODT'] = pd.to_datetime(df['FECHAASIGNADODT'], format='%d/%m/%Y', errors='coerce').dt.date
        df['FECHACIERREEMBALAJE'] = pd.to_datetime(df['FECHACIERREEMBALAJE'], format='%d/%m/%Y', errors='coerce').dt.date

        # Eliminar filas donde FECHADECREACIONDT es nulo
        df = df.dropna(subset=['FECHADECREACIONDT'])

       
        # Convertir la columna 'AVANCE' y 'TOTALREPUESTOS' a tipo numérico
        df['AVANCE'] = pd.to_numeric(df['AVANCE'], errors='coerce') 
        df['TOTALREPUESTOS'] = pd.to_numeric(df['TOTALREPUESTOS'], errors='coerce')  
        df['NUMERODEPIEZAS'] = pd.to_numeric(df['NUMERODEPIEZAS'], errors='coerce')
        df['TOTALREPUESTOS'] = pd.to_numeric(df['TOTALREPUESTOS'], errors='coerce')
        
        # Rellenar valores nulos en 'AVANCE' y 'TOTALREPUESTOS' con 0
        df['AVANCE'] = df['AVANCE'].fillna(0)
        df['TOTALREPUESTOS'] = df['TOTALREPUESTOS'].fillna(0)
        df['NUMERODEPIEZAS'] = df['NUMERODEPIEZAS'].fillna(0)

        
        # Crear la columna 'LINEASPENDIENTES'
        df['LINEASPENDIENTES'] = np.where(
            (df['AVANCE'] / 100.00) == 0,  # Condición 1
            df['TOTALREPUESTOS'],          # Valor si la condición 1 es verdadera
            np.where(
                (df['AVANCE'] / 100.00) == 1,  # Condición 2
                0,                             # Valor si la condición 2 es verdadera
                df['TOTALREPUESTOS'] - (df['TOTALREPUESTOS'] * (df['AVANCE'] / 100.00))  # Valor por defecto
            )
        )
        df['LINEASPENDIENTES'] = df['LINEASPENDIENTES'].astype(float).astype(int)
        
        # Crear la columna 'FLGP'
        df_calendario = calendario(engine)
        
        df["_FECHA_ENTREGA"] = df.apply(
            lambda row: calcular_fecha_entrega(
                row["FECHADECREACIONDT"],
                row["TOTALREPUESTOS"],
                row["NOMBREDELTRANSPORTISTA"],
                df_calendario
            ) if pd.notnull(row["FECHADECREACIONDT"]) else None,
            axis=1
        )
        
        fecha_actual = datetime.datetime.now().date()
        
        condiciones = [
            # Condición 1
            (df["FECHACIERREEMBALAJE"].isna()) & (df["AVANCE"] == 100),
            
            # Condición 2
            df["FECHACIERREEMBALAJE"].isna() 
            & (df["AVANCE"] < 100) 
            & (fecha_actual > df["_FECHA_ENTREGA"]),
            
            # Condición 3
            (df["_FECHA_ENTREGA"] >= fecha_actual) 
            & (df["AVANCE"] < 100),
            
            # Condición 4
            (df["_FECHA_ENTREGA"] < fecha_actual) 
            & (df["AVANCE"] < 100),
            
            # Condición 5
            df["FECHACIERREEMBALAJE"] > df["_FECHA_ENTREGA"],
            
            # Condición 6
            (df["FECHACIERREEMBALAJE"] <= df["_FECHA_ENTREGA"]) 
            & (df["AVANCE"] == 100)
        ]
        
        df["FLGP"] = np.select(
            condlist=condiciones,
            choicelist=["OK", "NG", "PT", "NG", "NG", "OK"],
            default="ERROR"
        )        

        df = df.drop(columns=["_FECHA_ENTREGA"])
        
        df['VOLUMEN'] = (df['NUMERODEPIEZAS'] * df['TOTALREPUESTOS']).astype(float).astype(int)

        df["FECHA_ENTREGA"] = df.apply(
            lambda row: calcular_fecha_entrega(
                row["FECHADECREACIONDT"],
                row["TOTALREPUESTOS"],
                row["NOMBREDELTRANSPORTISTA"],
                df_calendario
            ) if pd.notnull(row["FECHADECREACIONDT"]) else None,
            axis=1
        )        
        
        # Convertir columnas a tipo entero
        df['NUMERODEPIEZAS'] = df['NUMERODEPIEZAS'].astype(float).astype(int)
        df['TOTALREPUESTOS'] = df['TOTALREPUESTOS'].astype(float).astype(int)

        
        #Convertir columnas a tipo float
        df['AVANCE'] = df['AVANCE'].astype(float)

        # Eliminar filas donde USUARIOEMBALAJE es una cadena vacía y AVANCE es 100%
        df = df[~((df['USUARIOEMBALAJE'].fillna('').str.strip() == '') & (df['AVANCE'] == 100))]
        
        # Eliminar filas donde USUARIOEMNALAJE inicia con SP0 
        df = df[~df['USUARIOEMBALAJE'].str.startswith('SP0', na=False)]
        
        logging.info("Proceso de limpieza terminado.")
 
        # Guardar el DataFrame limpio
        output_dir = os.path.join('data', 'processed')  # Ruta relativa al directorio src\data\processed
        os.makedirs(output_dir, exist_ok=True)  # Crea la carpeta si no existe
        df.to_csv(os.path.join(output_dir, 'despacho3001_limpio.csv'), index=False, encoding='utf-8')  # Guardar el archivo CSV        return df
        logging.info("DataFrame limpio guardado exitosamente.")
        return df 
        
    except Exception as e:
        logging.error(f"Error durante la limpieza y transformación: {e}")
        return None    

def insertar_datos(df, engine):
    tabla_destino = 'tbl_despacho_3001'
    tabla_log = 'tbl_log'

    if df.empty:
        logging.warning("El DataFrame está vacío. No se insertaron datos.")
        return

    try:
        # Verificar columnas
        columnas_esperadas = [
            'TRANSPORTE','FECHADECREACIONDT','DESTMERCANCIA','FECHAASIGNADODT','HORAASIGNADODT',
            'FECHACIERREEMBALAJE','HORACIERREEMBALAJE','USUARIOEMBALAJE','AVANCE','NUMERODECAJAS',
            'NUMERODEPIEZAS','TOTALREPUESTOS','CANTIDADENTREGAS','NOMBREDELTRANSPORTISTA','AGENCIATRANSPORTE',
            'STATGLOBALTRANSP','ESTATUSDEORDENDETRANSPORTE','PESOTOTAL','VOLUMENTOTAL','LINEASPENDIENTES',
            'FLGP','VOLUMEN','FECHA_ENTREGA'
        ]
        if not all(col in df.columns for col in columnas_esperadas):
            logging.error("El DataFrame no tiene las columnas esperadas.")
            return

        # Borrar mes actual
        delete_query = f"""
        DELETE FROM {tabla_destino}
        WHERE EXTRACT(YEAR FROM fecha_de_creacion_dt) = EXTRACT(YEAR FROM CURRENT_DATE)
        AND EXTRACT(MONTH FROM fecha_de_creacion_dt) = EXTRACT(MONTH FROM CURRENT_DATE);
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
        SELECT transporte
        FROM tbl_despacho_3001
        """
        with engine.connect() as conn:
           pendientes_existentes = pd.read_sql(pendientes_query, conn)
           pendientes_existentes['transporte'] = pd.read_sql(pendientes_query, conn)['transporte'].tolist()
        
        # Filtrar registros nuevos
        df_nuevos = df[~df['TRANSPORTE'].isin(pendientes_existentes['transporte'])]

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

        df = cargar_datos('data\\raw\\templates\\local.csv')
        if df is not None:
             df = limpiar_transformar_datos(df,engine)
             if df is not None:
                 insertar_datos(df, engine)
                 logging.info("Ejecución del ETL completada con éxito.")
    except Exception as e:
        logging.error(f"Error inesperado en la ejecución del ETL: {e}")
        
         
if __name__ == "__main__":
    main()