import os

#Temporalmente no se usa
def borrar_archivo(ruta_archivo):
    try:
        if os.path.exists(ruta_archivo):
            os.remove(ruta_archivo)
            print(f"Archivo eliminado: {ruta_archivo}")
        else:
            print(f"El archivo no existe: {ruta_archivo}")
    except PermissionError:
        print(f"No se tienen permisos para borrar el archivo: {ruta_archivo}")
    except Exception as e:
        print(f"Error al intentar borrar el archivo: {ruta_archivo}. Detalle del error: {e}")

'''
# Ruta completa del archivo a eliminar
ruta = "C:/Usuarios/TuUsuario/Documentos/archivo_prueba.txt"

# Llamar a la función para eliminar el archivo
borrar_archivo(ruta)
'''