import os
import pandas as pd

def convertir_excel_a_csv(directorio_origen, directorio_destino):
    """
    Convierte todos los archivos Excel en un directorio a formato CSV.

    Args:
        directorio_origen (str): Ruta del directorio con los archivos Excel.
        directorio_destino (str): Ruta del directorio donde se guardarán los archivos CSV.
    """
    # Crear el directorio destino si no existe
    os.makedirs(directorio_destino, exist_ok=True)

    # Obtener todos los archivos Excel en el directorio origen
    archivos_excel = [archivo for archivo in os.listdir(directorio_origen) if archivo.endswith(('.xlsx', '.xls'))]

    if not archivos_excel:
        print("No se encontraron archivos Excel en el directorio.")
        return

    for archivo in archivos_excel:
        try:
            ruta_excel = os.path.join(directorio_origen, archivo)
            nombre_salida = os.path.splitext(archivo)[0] + '.csv'
            ruta_csv = os.path.join(directorio_destino, nombre_salida)

            # Leer el archivo Excel y convertirlo a CSV
            df = pd.read_excel(ruta_excel, engine='openpyxl')
            df.to_csv(ruta_csv, index=False, encoding='utf-8')

            print(f"Archivo convertido: {archivo} -> {nombre_salida}")
        except Exception as e:
            print(f"Error al convertir {archivo}: {e}")

# Configuración de rutas
directorio_origen = r"C:\Users\ricardo.cisterna\Downloads\lt22"  # Carpeta con archivos Excel
directorio_destino = r"C:\Users\ricardo.cisterna\Downloads\lt22\csv"  # Carpeta para guardar archivos CSV

# Llamar a la función
convertir_excel_a_csv(directorio_origen, directorio_destino)
