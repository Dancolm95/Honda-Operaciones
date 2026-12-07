import subprocess
import os

import os

# Obtener la carpeta donde está este script
carpeta_actual = os.path.dirname(os.path.abspath(__file__))

import sys
print(sys.executable)



# Lista de scripts a ejecutar
scripts = [
    "charlas.py",
    "cincos.py",
    "despacho_3001.py",
    "despacho_3005.py",
  #  "extornos.py",
    "indicador_produccion.py",
    "lt22.py",
    "produccion.py",
  # "reclamos.py",
    "seguridad.py",
 #   "usuarios.py"
]

# Usa el mismo Python que ejecuta este script
python_exe = sys.executable  

for script in scripts:
    ruta_script = os.path.join(carpeta_actual, script)

    if os.path.exists(ruta_script):
        print(f"✅ Ejecutando {script} con {python_exe}...")
        resultado = subprocess.run([python_exe, ruta_script], capture_output=True, text=True)
        print(f"📄 Salida de {script}:\n{resultado.stdout}")
        print(f"⚠️ Errores de {script}:\n{resultado.stderr}" if resultado.stderr else "✅ Sin errores.")
    else:
        print(f"❌ El archivo {script} no existe en {carpeta_actual}.")