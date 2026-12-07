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

from datetime import timedelta

def calcular_fecha_entrega(fecha_inicial, via, lineas, df_calendario):
    # Convertir fecha_inicial a datetime si es una cadena
    if isinstance(fecha_inicial, str):
        fecha_inicial = datetime.strptime(fecha_inicial, '%Y-%m-%d')
    
    # Asegurarse de que la columna 'fecha_calendario' sea de tipo datetime
    if not pd.api.types.is_datetime64_any_dtype(df_calendario['fecha_calendario']):
        df_calendario['fecha_calendario'] = pd.to_datetime(df_calendario['fecha_calendario'])    
    
    # Calcular el Lead Time (lt1)
    if via == 'Courier (exp.)':
        lt1 = 1
    elif via == 'Aereo Urgente':
        lt1 = 1
    elif via == 'Aereo (exp.)':
        lt1 = 4
    elif via == 'Reposición':
        lt1 = 4
"""
        if lineas <= 100:
            lt1 = 2
        elif 100 < lineas <= 350:
            lt1 = 4
        elif 350 < lineas <= 500:
            lt1 = 6
        elif 500 < lineas <= 800:
            lt1 = 8
        elif lineas > 800:
            lt1 = 11
"""
    elif via == 'Maritimo (exp.)':
        lt1 = 4
"""
        if lineas <= 100:
            lt1 = 2
        elif 100 < lineas <= 350:
            lt1 = 4
        elif 350 < lineas <= 500:
            lt1 = 6
        elif 500 < lineas <= 800:
            lt1 = 8
        elif lineas > 800:
            lt1 = 11
 """
    else:
        lt1 = 0  #

    # Calcular la fecha de entrega
    contador = 0
    fecha_entrega = fecha_inicial

    while contador < lt1:
        fecha_entrega += timedelta(days=1)  # Incrementar un día
        # Verificar si el día es hábil
        if df_calendario[df_calendario['fecha_calendario'] == fecha_entrega]['es_dia_habil'].values[0] == 1:
            contador += 1  # Si el día es hábil, sumar al contador

    return fecha_entrega
    
# engine = obtener_conexion_postgresql()
# df_calendario = calendario(engine)

# entrega = calcular_fecha_entrega('2025-01-23','Maritimo (exp.)',209,df_calendario)
# print(entrega)    