"""
Gestor de configuración del sistema
"""
import json
import os
from pathlib import Path
from typing import Dict, Any

class ConfigManager:
    def __init__(self, config_file: str = "config/settings.json"):
        """Inicializar gestor de configuración"""
        self.config_file = Path(config_file)
        self.settings = self.load_settings()
        
    def load_settings(self) -> Dict[str, Any]:
        """Cargar configuración desde archivo"""
        default_settings = {
            "system": {
                "company_name": "Empresa de Papel S.A.",
                "currency": "$",
                "weight_unit": "lb",
                "language": "es"
            },
            "production": {
                "min_weight_per_roll": 5.0,
                "max_weight_per_roll": 50.0,
                "max_waste_percentage": 10.0
            },
            "incentives": {
                "base_rate": 0.50,
                "daily_minimum": 100.0
            },
            "barcode": {
                "prefix": "HL",
                "include_date": True,
                "include_time": True
            }
        }
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_settings = json.load(f)
                    # Merge con valores por defecto
                    default_settings.update(loaded_settings)
            except Exception as e:
                print(f"Error cargando configuración: {e}")
                
        return default_settings
        
    def save_settings(self):
        """Guardar configuración en archivo"""
        try:
            self.config_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error guardando configuración: {e}")
            return False
            
    def get_setting(self, section: str, key: str, default=None):
        """Obtener un valor de configuración"""
        return self.settings.get(section, {}).get(key, default)
        
    def set_setting(self, section: str, key: str, value):
        """Establecer un valor de configuración"""
        if section not in self.settings:
            self.settings[section] = {}
        self.settings[section][key] = value
        self.save_settings()
        