"""
Manejador de base de datos SQLite
"""
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

class DatabaseHandler:
    def __init__(self, db_path: str = "data/production.db"):
        """Inicializar manejador de base de datos"""
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = None
        self.cursor = None
        
    def connect(self):
        """Establecer conexión con la base de datos"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            self.cursor = self.connection.cursor()
            return True
        except sqlite3.Error as e:
            print(f"Error conectando a la base de datos: {e}")
            return False
            
    def disconnect(self):
        """Cerrar conexión con la base de datos"""
        if self.connection:
            self.connection.close()
            
    def initialize_database(self):
        """Crear tablas si no existen"""
        if not self.connect():
            return False
            
        try:
            # Tabla de Materia Prima
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS materia_prima (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    codigo_lote TEXT UNIQUE NOT NULL,
                    tipo_papel TEXT NOT NULL CHECK(tipo_papel IN ('blanco', 'marrón')),
                    peso_inicial REAL NOT NULL,
                    peso_actual REAL NOT NULL,
                    fecha_recepcion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    proveedor TEXT,
                    estado TEXT DEFAULT 'disponible',
                    observaciones TEXT
                )
            ''')
            
            # Tabla de Operarios
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS operarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    codigo TEXT UNIQUE NOT NULL,
                    nombre TEXT NOT NULL,
                    activo INTEGER DEFAULT 1,
                    tasa_incentivo REAL DEFAULT 0,
                    fecha_ingreso TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Tabla de Máquinas
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS maquinas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    numero TEXT UNIQUE NOT NULL,
                    descripcion TEXT,
                    activa INTEGER DEFAULT 1,
                    capacidad_maxima REAL,
                    ultimo_mantenimiento TIMESTAMP
                )
            ''')
            
            # Tabla de Producción
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS produccion (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    codigo_barras TEXT UNIQUE NOT NULL,
                    tipo_papel TEXT NOT NULL,
                    tipo_hilo TEXT NOT NULL CHECK(tipo_hilo IN ('Z', 'S')),
                    peso REAL NOT NULL,
                    id_operario INTEGER NOT NULL,
                    id_maquina INTEGER NOT NULL,
                    id_materia_prima INTEGER NOT NULL,
                    fecha_produccion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (id_operario) REFERENCES operarios (id),
                    FOREIGN KEY (id_maquina) REFERENCES maquinas (id),
                    FOREIGN KEY (id_materia_prima) REFERENCES materia_prima (id)
                )
            ''')
            
            # Tabla de Desperdicios
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS desperdicios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_materia_prima INTEGER NOT NULL,
                    peso_desperdicio REAL NOT NULL,
                    porcentaje_desperdicio REAL NOT NULL,
                    fecha_calculo TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    observaciones TEXT,
                    FOREIGN KEY (id_materia_prima) REFERENCES materia_prima (id)
                )
            ''')
            
            # Tabla de Incentivos
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS incentivos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_operario INTEGER NOT NULL,
                    periodo TEXT NOT NULL,
                    total_producido REAL NOT NULL,
                    incentivo_calculado REAL NOT NULL,
                    fecha_calculo TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    pagado INTEGER DEFAULT 0,
                    FOREIGN KEY (id_operario) REFERENCES operarios (id)
                )
            ''')
            
            self.connection.commit()
            print("Base de datos inicializada correctamente")
            return True
            
        except sqlite3.Error as e:
            print(f"Error inicializando base de datos: {e}")
            return False
        finally:
            self.disconnect()
    
    # Métodos CRUD para Materia Prima
    def add_materia_prima(self, data: Dict[str, Any]) -> int:
        """Agregar nueva materia prima"""
        if not self.connect():
            return -1
            
        try:
            query = '''
                INSERT INTO materia_prima 
                (codigo_lote, tipo_papel, peso_inicial, peso_actual, proveedor, estado)
                VALUES (?, ?, ?, ?, ?, ?)
            '''
            self.cursor.execute(query, (
                data['codigo_lote'],
                data['tipo_papel'],
                data['peso_inicial'],
                data['peso_inicial'],  # peso_actual inicialmente igual al inicial
                data.get('proveedor', ''),
                'disponible'
            ))
            self.connection.commit()
            return self.cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Error agregando materia prima: {e}")
            return -1
        finally:
            self.disconnect()
    
    # Más métodos CRUD...
    # Se continuará en el siguiente bloque