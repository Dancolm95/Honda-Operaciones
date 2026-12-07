import os
import shutil

def copiar_archivos(origen, destino_relativo):
    """
    Copia todos los archivos de una carpeta origen a una carpeta destino relativa al proyecto,
    evitando sobrescribir si el archivo ya existe.
    
    :param origen: Ruta de la carpeta de origen (puede ser absoluta o relativa).
    :param destino_relativo: Ruta relativa dentro del proyecto donde se copiarán los archivos.
    """
    # Obtener la ruta absoluta del destino basado en la carpeta actual
    ruta_destino = os.path.join(os.getcwd(), destino_relativo)

    # Verificar si las rutas existen
    if not os.path.exists(origen):
        print(f"La carpeta origen '{origen}' no existe.")
        return

    if not os.path.exists(ruta_destino):
        print(f"La carpeta destino '{ruta_destino}' no existe. Creando carpeta...")
        os.makedirs(ruta_destino)

    # Iterar sobre los archivos en la carpeta origen
    for archivo in os.listdir(origen):
        ruta_origen = os.path.join(origen, archivo)
        ruta_destino_completo = os.path.join(ruta_destino, archivo)

        # Verificar si es un archivo (ignorar carpetas)
        if os.path.isfile(ruta_origen):
            # Copiar solo si no existe en el destino
            if not os.path.exists(ruta_destino_completo):
                print(f"Copiando: {ruta_origen} -> {ruta_destino_completo}")
                shutil.copy(ruta_origen, ruta_destino_completo)
            else:
                print(f"El archivo ya existe: {ruta_destino_completo}. No se sobrescribirá.")

    print("Copia completada.")

# Ejemplo de uso
carpeta_origen = r"C:\Users\ricardo.cisterna\Downloads\lt22"  # Ruta absoluta
carpeta_destino_relativa = "plantillas_csv"  # Carpeta dentro del proyecto

copiar_archivos(carpeta_origen, carpeta_destino_relativa)
