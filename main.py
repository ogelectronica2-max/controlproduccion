"""
SISTEMA DE CONTROL DE PRODUCCIÓN - EMPRESA DE PAPEL
Versión final completa - CORREGIDA
"""
import sys
import os
from pathlib import Path
import traceback

# Añadir ruta de src al path
sys.path.append(str(Path(__file__).parent / 'src'))

def main():
    """Función principal del sistema"""
    try:
        import customtkinter as ctk
        from src.database.db_operations import DBOperations
        
        # Primero verificar si existe MainWindow con 2 o 3 parámetros
        try:
            # Intentar importar config_manager
            from src.modules.config_manager import ConfigManager
            config_exists = True
        except ImportError:
            config_exists = False
            print("⚠️  ConfigManager no encontrado. Creando configuración básica...")
        
        # Importar MainWindow
        from src.ui.main_window import MainWindow
        
        print("=" * 60)
        print("  SISTEMA DE CONTROL DE PRODUCCIÓN")
        print("  EMPRESA DE PAPEL - VERSIÓN COMPLETA")
        print("=" * 60)
        
        # Configurar apariencia
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Inicializar base de datos
        db = DBOperations()
        if not db.initialize_database():
            print("❌ Error inicializando base de datos")
            input("Presiona Enter para salir...")
            return
        
        print("✅ Base de datos inicializada")
        
        # Crear ventana principal
        root = ctk.CTk()
        root.title("Sistema de Control de Producción - Empresa de Papel")
        root.geometry("1200x700")
        
        # Centrar ventana
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f'{width}x{height}+{x}+{y}')
        
        # Crear ventana principal (manejar ambos casos)
        try:
            # Intentar con 3 argumentos
            if config_exists:
                config = ConfigManager()
                app = MainWindow(root, db, config)
            else:
                # Crear configuración básica
                class SimpleConfig:
                    def __init__(self):
                        self.settings = {
                            'system': {
                                'company_name': 'Empresa de Papel S.A.',
                                'currency': '$',
                                'weight_unit': 'lb'
                            }
                        }
                    def get_setting(self, section, key, default=None):
                        return self.settings.get(section, {}).get(key, default)
                
                config = SimpleConfig()
                app = MainWindow(root, db, config)
                
        except TypeError as e:
            if "takes 2 positional arguments but 3 were given" in str(e):
                # MainWindow solo acepta 2 argumentos
                app = MainWindow(root, db)
            else:
                # Otro error
                raise
        
        print("✅ Interfaz cargada correctamente")
        print("✅ Sistema listo para usar")
        print("=" * 60)
        
        # Ejecutar aplicación
        root.mainloop()
        
    except ImportError as e:
        print(f"❌ Error de importación: {e}")
        print("\nDependencias faltantes. Instale con:")
        print("pip install customtkinter Pillow python-barcode reportlab pandas openpyxl")
        input("\nPresiona Enter para salir...")
    
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        traceback.print_exc()
        input("\nPresiona Enter para salir...")

if __name__ == "__main__":
    main()