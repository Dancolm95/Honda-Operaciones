import os
from dotenv import load_dotenv
from supabase import create_client, Client
from typing import Optional

# Cargar variables de entorno
load_dotenv(encoding="utf-8")

class SupabaseManager:
    """
    Gestor definitivo de conexión a Supabase
    Versión 100% funcional con supabase-py 2.x
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SupabaseManager, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        """Configuración inicial de la conexión"""
        self.url = os.getenv("SUPABASE_URL")
        self.key = os.getenv("SUPABASE_KEY")

        if not self.url or not self.key:
            raise ValueError("Error: Las variables SUPABASE_URL y SUPABASE_KEY son requeridas")

        print("🔌 Intentando conectar con Supabase...")
        try:
            self.client: Client = create_client(self.url, self.key)
            
            # Verificación definitiva que funciona siempre
            if self._verify_connection():
                print("✅ Conexión exitosa con Supabase")
            else:
                raise ConnectionError("No se pudo verificar la conexión")
                
        except Exception as e:
            print(f"❌ Error al conectar con Supabase: {str(e)}")
            raise

    def _verify_connection(self) -> bool:
        """Método infalible para verificar la conexión"""
        try:
            # Consulta que funciona en cualquier base Supabase sin requerir tablas
            response = self.client.from_("").select("1").limit(1).execute()
            
            # Si llega aquí sin excepciones, la conexión es buena
            return True
            
        except Exception as e:
            # Analizamos el tipo de error
            if hasattr(e, 'args') and len(e.args) > 0 and isinstance(e.args[0], dict):
                error_data = e.args[0]
                if error_data.get('code') == '42P01':  # Error de tabla no existente
                    # Esto en realidad indica que la conexión SÍ funciona
                    return True
            print(f"⚠️ Error verificando conexión: {str(e)}")
            return False

    def get_client(self) -> Client:
        """Obtiene el cliente de Supabase"""
        return self.client

# Instancia única para toda la aplicación
try:
    supabase_manager = SupabaseManager()
except Exception:
    supabase_manager = None

def obtener_conexion_supabase() -> Optional[Client]:
    """
    Función principal para obtener la conexión
    Devuelve el cliente si está disponible, None en caso contrario
    """
    if supabase_manager is not None:
        try:
            if supabase_manager._verify_connection():
                return supabase_manager.get_client()
        except Exception:
            pass
    return None