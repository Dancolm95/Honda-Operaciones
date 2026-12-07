import os
import pandas as pd

def unir_archivos_csv(directorio_origen, archivo_salida):
    """
    Une todos los archivos CSV en el directorio especificado en un solo archivo CSV.

    :param directorio_origen: Ruta al directorio que contiene los archivos CSV.
    :param archivo_salida: Ruta y nombre del archivo CSV combinado.
    """
    # Obtener todos los archivos CSV en el directorio
    archivos_csv = [archivo for archivo in os.listdir(directorio_origen) if archivo.endswith('.csv')]

    if not archivos_csv:
        print("No se encontraron archivos CSV en el directorio.")
        return

    print(f"Archivos CSV encontrados: {archivos_csv}")

    # Lista para almacenar los DataFrames
    dataframes = []

    # Leer y agregar cada archivo CSV a la lista
    for archivo in archivos_csv:
        ruta_csv = os.path.join(directorio_origen, archivo)
        print(f"Procesando archivo: {archivo}")
        try:
            df = pd.read_csv(ruta_csv, encoding='utf-8')
            dataframes.append(df)
        except Exception as e:
            print(f"Error al procesar {archivo}: {e}")

    # Combinar todos los DataFrames en uno solo
    if dataframes:
        df_combinado = pd.concat(dataframes, ignore_index=True)
        print(f"Guardando archivo combinado en: {archivo_salida}")

        # Guardar el DataFrame combinado en un nuevo archivo CSV
        df_combinado.to_csv(archivo_salida, index=False, encoding='utf-8')
        print(f"Archivo combinado creado exitosamente: {archivo_salida}")
    else:
        print("No se pudieron combinar los archivos.")

# Configuración de rutas
directorio_origen = r"C:\Users\ricardo.cisterna\Downloads\lt22\csv"  # Carpeta con archivos CSV
archivo_salida = r"C:\Users\ricardo.cisterna\Downloads\lt22\csv\archivos_combinados.csv"  # Ruta del archivo combinado

# Llamar a la función
unir_archivos_csv(directorio_origen, archivo_salida)
