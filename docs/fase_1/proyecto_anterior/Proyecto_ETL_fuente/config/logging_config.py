import os
import sys
import logging

def configurar_logging(nombre_archivo):
  log_dir = 'logs'
  os.makedirs(log_dir, exist_ok=True)
  log_file = os.path.join(log_dir, nombre_archivo)
    
  try:
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, mode='w', encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        logging.info("Configuración del logging completada correctamente.")
  except Exception as e:
        print(f"Error configurando el logging: {e}")

# Uso de la función
test_logger = configurar_logging('log_etl_charlas.txt')


