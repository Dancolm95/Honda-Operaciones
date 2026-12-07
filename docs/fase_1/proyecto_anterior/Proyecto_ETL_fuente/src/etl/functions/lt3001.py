import pandas as pd
import sys
import logging
import os
from datetime import datetime, timedelta
# Agregar la raíz del proyecto al PATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), *([".."] * 3))))
from config.settings import obtener_conexion_postgresql  # Asegúrate de que esta función esté definida correctamente
from src.etl.functions.calendario import calendario

# Configuración básica del logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def calcular_fecha_entrega(fecha_inicial, lineas, transporte, df_calendario):

    if transporte == 'OLVA COURIER S.A.C.':
        lt1 = 0
    elif transporte != 'OLVA COURIER S.A.C.':
        lt1 = 1
"""
    elif transporte != 'OLVA COURIER S.A.C.' and 60 < lineas <= 80:
        lt1 = 2
    elif transporte != 'OLVA COURIER S.A.C.' and lineas >= 81:
        lt1 = 3
 """
    else:
        raise ValueError("Condición no válida para calcular lt1.")

    # Calcular la fecha de entrega
    dh = 0
    lt2 = lt1
    fecha_entrega = fecha_inicial

    while dh <= lt2:
        # Avanzar la fecha por lt1 días
        fecha_entrega = fecha_inicial + timedelta(days=lt1)
        
        # Filtrar el DataFrame 'calendario' para el rango de fechas
        rango_fechas = df_calendario[
            (df_calendario['fecha_calendario'] >= fecha_inicial) &
            (df_calendario['fecha_calendario'] <= fecha_entrega)
        ]
        
        # Calcular el número de días hábiles en el rango
        dh = rango_fechas['es_dia_habil'].sum()
        
        # Incrementar lt1 si no se cumplen los días hábiles
        lt1 += 1

    return fecha_entrega

# def main():
#     # Obtener el engine de la base de datos
#     engine = obtener_conexion_postgresql()
    
#     # Verificar si el engine es válido
#     if engine is None:
#         logging.error("No se pudo establecer la conexión a la base de datos.")
#         return
    
#     # Llamar a la función calendario
#     df_calendario = calendario(engine)  # Asegúrate de que la función calendario reciba engine y devuelva un DataFrame
    
#     # Verificar si se obtuvieron datos
#     if df_calendario.empty:
#         logging.warning("No se encontraron datos en la tabla tbl_calendario.")
#     else:
#         # Convertir la fecha inicial a formato date
#         fecha_inicial = datetime.strptime('2025-01-03', '%Y-%m-%d').date()  # Fecha inicial en formato date
#         lineas = 6  # Número de líneas
#         transporte = "OTRO TRANSPORTISTA"  # Nombre del transportista

#         # Calcular la fecha de entrega
#         fecha_entrega = calcular_fecha_entrega(fecha_inicial, lineas, transporte, df_calendario)
#         print(f"Fecha de entrega calculada: {fecha_entrega}")

# if __name__ == "__main__":
#     main()