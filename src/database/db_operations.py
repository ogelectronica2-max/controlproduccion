"""
Operaciones CRUD completas para la base de datos
"""
import sqlite3
from datetime import datetime, date
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import json

from .models import *

class DBOperations:
    def __init__(self, db_path: str = "data/production.db"):
        """Inicializar operaciones de base de datos"""
        self.db_path = Path(db_path)
        self.connection = None
        
    def connect(self) -> sqlite3.Connection:
        """Establecer conexión con la base de datos"""
        try:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            return self.connection
        except sqlite3.Error as e:
            print(f"Error conectando a la base de datos: {e}")
            raise
    
    def disconnect(self):
        """Cerrar conexión"""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def initialize_database(self):
        """Inicializar base de datos con todas las tablas"""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            # Tabla de Materia Prima
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS materia_prima (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    codigo_lote TEXT UNIQUE NOT NULL,
                    tipo_papel TEXT NOT NULL,
                    peso_inicial REAL NOT NULL CHECK(peso_inicial > 0),
                    peso_actual REAL NOT NULL CHECK(peso_actual >= 0),
                    fecha_recepcion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    proveedor TEXT,
                    estado TEXT DEFAULT 'disponible',
                    observaciones TEXT,
                    activo INTEGER DEFAULT 1,
                    CHECK (peso_actual <= peso_inicial)
                )
            ''')
            
            # Tabla de Operarios
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS operarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    codigo TEXT UNIQUE NOT NULL,
                    nombre TEXT NOT NULL,
                    activo INTEGER DEFAULT 1,
                    tasa_incentivo REAL DEFAULT 0 CHECK(tasa_incentivo >= 0),
                    fecha_ingreso TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Tabla de Máquinas
            cursor.execute('''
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
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS produccion (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    codigo_barras TEXT UNIQUE NOT NULL,
                    tipo_papel TEXT NOT NULL,
                    tipo_hilo TEXT NOT NULL,
                    peso REAL NOT NULL CHECK(peso > 0),
                    id_operario INTEGER NOT NULL,
                    id_maquina INTEGER NOT NULL,
                    id_materia_prima INTEGER NOT NULL,
                    fecha_produccion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    observaciones TEXT,
                    FOREIGN KEY (id_operario) REFERENCES operarios (id) ON DELETE RESTRICT,
                    FOREIGN KEY (id_maquina) REFERENCES maquinas (id) ON DELETE RESTRICT,
                    FOREIGN KEY (id_materia_prima) REFERENCES materia_prima (id) ON DELETE RESTRICT
                )
            ''')
            
            # Tabla de Desperdicios
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS desperdicios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_materia_prima INTEGER NOT NULL,
                    peso_desperdicio REAL NOT NULL CHECK(peso_desperdicio >= 0),
                    porcentaje_desperdicio REAL NOT NULL CHECK(porcentaje_desperdicio >= 0 AND porcentaje_desperdicio <= 100),
                    fecha_calculo TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    observaciones TEXT,
                    FOREIGN KEY (id_materia_prima) REFERENCES materia_prima (id) ON DELETE CASCADE
                )
            ''')
            
            # Tabla de Incentivos
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS incentivos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_operario INTEGER NOT NULL,
                    periodo TEXT NOT NULL,
                    total_producido REAL NOT NULL CHECK(total_producido >= 0),
                    incentivo_calculado REAL NOT NULL CHECK(incentivo_calculado >= 0),
                    fecha_calculo TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    pagado INTEGER DEFAULT 0,
                    FOREIGN KEY (id_operario) REFERENCES operarios (id) ON DELETE CASCADE
                )
            ''')
            
            # Tabla de Configuración
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS configuracion (
                    clave TEXT PRIMARY KEY,
                    valor TEXT NOT NULL,
                    descripcion TEXT,
                    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Insertar configuración por defecto
            config_default = [
                ('empresa_nombre', 'Empresa de Papel S.A.', 'Nombre de la empresa'),
                ('empresa_direccion', 'Calle Principal #123', 'Dirección de la empresa'),
                ('empresa_telefono', '809-555-1234', 'Teléfono de la empresa'),
                ('tasa_incentivo_base', '0.5', 'Tasa base de incentivo por libra producida'),
                ('peso_minimo_rollo', '5', 'Peso mínimo por rollo en libras'),
                ('peso_maximo_rollo', '50', 'Peso máximo por rollo en libras'),
                ('desperdicio_maximo_aceptable', '8', 'Porcentaje máximo de desperdicio aceptable'),
                ('meta_diaria_operario', '100', 'Meta diaria de producción por operario (lb)'),
                ('iva_porcentaje', '18', 'Porcentaje de IVA para cálculos'),
                ('unidad_peso', 'lb', 'Unidad de medida de peso')
            ]
            
            cursor.executemany('''
                INSERT OR IGNORE INTO configuracion (clave, valor, descripcion)
                VALUES (?, ?, ?)
            ''', config_default)
            
            # Insertar operarios por defecto
            operarios_default = [
                ('OP-001', 'Juan Pérez', 0.5),
                ('OP-002', 'María García', 0.5),
                ('OP-003', 'Carlos López', 0.5),
                ('OP-004', 'Ana Rodríguez', 0.5)
            ]
            
            for codigo, nombre, tasa in operarios_default:
                cursor.execute('''
                    INSERT OR IGNORE INTO operarios (codigo, nombre, tasa_incentivo)
                    SELECT ?, ?, ?
                    WHERE NOT EXISTS (SELECT 1 FROM operarios WHERE codigo = ?)
                ''', (codigo, nombre, tasa, codigo))
            
            # Insertar máquinas por defecto
            maquinas_default = [
                ('MQ-001', 'Máquina de Entorchado Principal', 1000),
                ('MQ-002', 'Máquina de Entorchado Secundaria', 800),
                ('MQ-003', 'Máquina de Corte Automático', 500)
            ]
            
            for numero, descripcion, capacidad in maquinas_default:
                cursor.execute('''
                    INSERT OR IGNORE INTO maquinas (numero, descripcion, capacidad_maxima)
                    SELECT ?, ?, ?
                    WHERE NOT EXISTS (SELECT 1 FROM maquinas WHERE numero = ?)
                ''', (numero, descripcion, capacidad, numero))
            
            conn.commit()
            print("✅ Base de datos inicializada correctamente")
            
            return True
            
        except sqlite3.Error as e:
            print(f"❌ Error inicializando base de datos: {e}")
            return False
        finally:
            self.disconnect()
    
    # ========== CRUD MATERIA PRIMA ==========
    def crear_materia_prima(self, mp: MateriaPrima) -> Optional[int]:
        """Crear nueva materia prima"""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO materia_prima 
                (codigo_lote, tipo_papel, peso_inicial, peso_actual, 
                 proveedor, estado, observaciones, activo)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                mp.codigo_lote,
                mp.tipo_papel,
                mp.peso_inicial,
                mp.peso_inicial,  # peso_actual inicial igual al inicial
                mp.proveedor,
                mp.estado,
                mp.observaciones,
                1
            ))
            
            conn.commit()
            return cursor.lastrowid
            
        except sqlite3.Error as e:
            print(f"Error creando materia prima: {e}")
            return None
        finally:
            self.disconnect()
    
    def obtener_materia_prima(self, 
                             estado: Optional[str] = None,
                             tipo_papel: Optional[str] = None,
                             solo_activos: bool = True) -> List[Dict]:
        """Obtener materia prima con filtros"""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            query = "SELECT * FROM materia_prima WHERE 1=1"
            params = []
            
            if solo_activos:
                query += " AND activo = 1"
            
            if estado:
                query += " AND estado = ?"
                params.append(estado)
            
            if tipo_papel:
                query += " AND tipo_papel = ?"
                params.append(tipo_papel)
            
            query += " ORDER BY fecha_recepcion DESC"
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            return [dict(row) for row in rows]
            
        except sqlite3.Error as e:
            print(f"Error obteniendo materia prima: {e}")
            return []
        finally:
            self.disconnect()
    
    def actualizar_materia_prima(self, mp_id: int, data: Dict[str, Any]) -> bool:
        """Actualizar materia prima"""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            # Construir query dinámicamente
            set_clause = ", ".join([f"{key} = ?" for key in data.keys()])
            values = list(data.values())
            values.append(mp_id)
            
            query = f"UPDATE materia_prima SET {set_clause} WHERE id = ?"
            cursor.execute(query, values)
            
            conn.commit()
            return cursor.rowcount > 0
            
        except sqlite3.Error as e:
            print(f"Error actualizando materia prima: {e}")
            return False
        finally:
            self.disconnect()
    
    # ========== CRUD OPERARIOS ==========
    def crear_operario(self, operario: Operario) -> Optional[int]:
        """Crear nuevo operario"""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO operarios (codigo, nombre, activo, tasa_incentivo)
                VALUES (?, ?, ?, ?)
            ''', (
                operario.codigo,
                operario.nombre,
                1 if operario.activo else 0,
                operario.tasa_incentivo
            ))
            
            conn.commit()
            return cursor.lastrowid
            
        except sqlite3.Error as e:
            print(f"Error creando operario: {e}")
            return None
        finally:
            self.disconnect()
    
    def obtener_operarios(self, solo_activos: bool = True) -> List[Dict]:
        """Obtener operarios"""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            query = "SELECT * FROM operarios"
            if solo_activos:
                query += " WHERE activo = 1"
            query += " ORDER BY codigo"
            
            cursor.execute(query)
            rows = cursor.fetchall()
            
            return [dict(row) for row in rows]
            
        except sqlite3.Error as e:
            print(f"Error obteniendo operarios: {e}")
            return []
        finally:
            self.disconnect()
    
    # ========== CRUD MÁQUINAS ==========
    def crear_maquina(self, maquina: Maquina) -> Optional[int]:
        """Crear nueva máquina"""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO maquinas (numero, descripcion, activa, capacidad_maxima)
                VALUES (?, ?, ?, ?)
            ''', (
                maquina.numero,
                maquina.descripcion,
                1 if maquina.activa else 0,
                maquina.capacidad_maxima
            ))
            
            conn.commit()
            return cursor.lastrowid
            
        except sqlite3.Error as e:
            print(f"Error creando máquina: {e}")
            return None
        finally:
            self.disconnect()
    
    def obtener_maquinas(self, solo_activas: bool = True) -> List[Dict]:
        """Obtener máquinas"""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            query = "SELECT * FROM maquinas"
            if solo_activas:
                query += " WHERE activa = 1"
            query += " ORDER BY numero"
            
            cursor.execute(query)
            rows = cursor.fetchall()
            
            return [dict(row) for row in rows]
            
        except sqlite3.Error as e:
            print(f"Error obteniendo máquinas: {e}")
            return []
        finally:
            self.disconnect()
    
    # ========== CRUD PRODUCCIÓN ==========
    def crear_produccion(self, produccion: Produccion) -> Optional[int]:
        """Crear nuevo registro de producción"""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO produccion 
                (codigo_barras, tipo_papel, tipo_hilo, peso, 
                 id_operario, id_maquina, id_materia_prima, observaciones)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                produccion.codigo_barras,
                produccion.tipo_papel,
                produccion.tipo_hilo,
                produccion.peso,
                produccion.id_operario,
                produccion.id_maquina,
                produccion.id_materia_prima,
                produccion.observaciones
            ))
            
            # Actualizar peso actual de materia prima
            cursor.execute('''
                UPDATE materia_prima 
                SET peso_actual = peso_actual - ?, 
                    estado = CASE 
                        WHEN peso_actual - ? <= 0 THEN 'terminado' 
                        ELSE 'en_proceso' 
                    END
                WHERE id = ?
            ''', (produccion.peso, produccion.peso, produccion.id_materia_prima))
            
            conn.commit()
            return cursor.lastrowid
            
        except sqlite3.Error as e:
            print(f"Error creando producción: {e}")
            return None
        finally:
            self.disconnect()
    
    def obtener_produccion(self, 
                          fecha_inicio: Optional[str] = None,
                          fecha_fin: Optional[str] = None,
                          id_operario: Optional[int] = None) -> List[Dict]:
        """Obtener producción con filtros"""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            query = '''
                SELECT p.*, o.nombre as operario_nombre, o.codigo as operario_codigo,
                       m.numero as maquina_numero, m.descripcion as maquina_descripcion,
                       mp.codigo_lote, mp.tipo_papel as lote_tipo_papel
                FROM produccion p
                LEFT JOIN operarios o ON p.id_operario = o.id
                LEFT JOIN maquinas m ON p.id_maquina = m.id
                LEFT JOIN materia_prima mp ON p.id_materia_prima = mp.id
                WHERE 1=1
            '''
            
            params = []
            
            if fecha_inicio and fecha_fin:
                query += " AND DATE(p.fecha_produccion) BETWEEN ? AND ?"
                params.extend([fecha_inicio, fecha_fin])
            
            if id_operario:
                query += " AND p.id_operario = ?"
                params.append(id_operario)
            
            query += " ORDER BY p.fecha_produccion DESC"
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            return [dict(row) for row in rows]
            
        except sqlite3.Error as e:
            print(f"Error obteniendo producción: {e}")
            return []
        finally:
            self.disconnect()
    
    # ========== CÁLCULO DE DESPERDICIOS ==========
    def calcular_desperdicio_lote(self, id_materia_prima: int) -> Optional[Dict]:
        """Calcular desperdicio para un lote de materia prima"""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            # Obtener datos del lote
            cursor.execute('''
                SELECT id, codigo_lote, tipo_papel, peso_inicial, peso_actual
                FROM materia_prima 
                WHERE id = ? AND activo = 1
            ''', (id_materia_prima,))
            
            lote = cursor.fetchone()
            if not lote:
                return None
            
            # Obtener producción total del lote
            cursor.execute('''
                SELECT SUM(peso) as total_producido
                FROM produccion 
                WHERE id_materia_prima = ?
            ''', (id_materia_prima,))
            
            produccion = cursor.fetchone()
            total_producido = produccion['total_producido'] or 0
            
            # Calcular desperdicio
            peso_inicial = lote['peso_inicial']
            desperdicio_absoluto = peso_inicial - total_producido
            desperdicio_porcentaje = (desperdicio_absoluto / peso_inicial * 100) if peso_inicial > 0 else 0
            
            # Registrar en tabla de desperdicios
            cursor.execute('''
                INSERT INTO desperdicios 
                (id_materia_prima, peso_desperdicio, porcentaje_desperdicio, observaciones)
                VALUES (?, ?, ?, ?)
            ''', (
                id_materia_prima,
                desperdicio_absoluto,
                desperdicio_porcentaje,
                f"Cálculo automático - Producción total: {total_producido:.2f} lb"
            ))
            
            # Actualizar estado del lote
            cursor.execute('''
                UPDATE materia_prima 
                SET estado = 'terminado'
                WHERE id = ?
            ''', (id_materia_prima,))
            
            conn.commit()
            
            return {
                'id_materia_prima': id_materia_prima,
                'codigo_lote': lote['codigo_lote'],
                'tipo_papel': lote['tipo_papel'],
                'peso_inicial': peso_inicial,
                'total_producido': total_producido,
                'desperdicio_absoluto': desperdicio_absoluto,
                'desperdicio_porcentaje': desperdicio_porcentaje,
                'peso_actual': lote['peso_actual']
            }
            
        except sqlite3.Error as e:
            print(f"Error calculando desperdicio: {e}")
            return None
        finally:
            self.disconnect()
    
    # ========== CÁLCULO DE INCENTIVOS ==========
    def calcular_incentivos_operario(self, 
                                    id_operario: int, 
                                    periodo: str) -> Optional[Dict]:
        """Calcular incentivos para un operario en un período"""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            # Obtener datos del operario
            cursor.execute('''
                SELECT id, codigo, nombre, tasa_incentivo
                FROM operarios 
                WHERE id = ? AND activo = 1
            ''', (id_operario,))
            
            operario = cursor.fetchone()
            if not operario:
                return None
            
            # Obtener producción del operario en el período
            # Formato de periodo: YYYY-MM
            fecha_inicio = f"{periodo}-01"
            
            # Calcular último día del mes
            from datetime import datetime
            dt = datetime.strptime(fecha_inicio, "%Y-%m-%d")
            if dt.month == 12:
                ultimo_dia = datetime(dt.year + 1, 1, 1)
            else:
                ultimo_dia = datetime(dt.year, dt.month + 1, 1)
            
            fecha_fin = (ultimo_dia - timedelta(days=1)).strftime("%Y-%m-%d")
            
            cursor.execute('''
                SELECT SUM(peso) as total_producido
                FROM produccion 
                WHERE id_operario = ? 
                AND DATE(fecha_produccion) BETWEEN ? AND ?
            ''', (id_operario, fecha_inicio, fecha_fin))
            
            produccion = cursor.fetchone()
            total_producido = produccion['total_producido'] or 0
            
            # Calcular incentivo
            tasa = operario['tasa_incentivo']
            incentivo_calculado = total_producido * tasa
            
            # Insertar o actualizar incentivo
            cursor.execute('''
                INSERT OR REPLACE INTO incentivos 
                (id_operario, periodo, total_producido, incentivo_calculado, pagado)
                VALUES (?, ?, ?, ?, 0)
            ''', (id_operario, periodo, total_producido, incentivo_calculado))
            
            conn.commit()
            
            return {
                'id_operario': id_operario,
                'operario_codigo': operario['codigo'],
                'operario_nombre': operario['nombre'],
                'periodo': periodo,
                'total_producido': total_producido,
                'tasa_incentivo': tasa,
                'incentivo_calculado': incentivo_calculado
            }
            
        except sqlite3.Error as e:
            print(f"Error calculando incentivos: {e}")
            return None
        finally:
            self.disconnect()
    
    # ========== CONFIGURACIÓN ==========
    def obtener_configuracion(self) -> Dict[str, str]:
        """Obtener toda la configuración"""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            cursor.execute("SELECT clave, valor FROM configuracion")
            rows = cursor.fetchall()
            
            config = {}
            for row in rows:
                config[row['clave']] = row['valor']
            
            return config
            
        except sqlite3.Error as e:
            print(f"Error obteniendo configuración: {e}")
            return {}
        finally:
            self.disconnect()
    
    def actualizar_configuracion(self, clave: str, valor: str) -> bool:
        """Actualizar configuración"""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO configuracion (clave, valor, fecha_actualizacion)
                VALUES (?, ?, CURRENT_TIMESTAMP)
            ''', (clave, valor))
            
            conn.commit()
            return True
            
        except sqlite3.Error as e:
            print(f"Error actualizando configuración: {e}")
            return False
        finally:
            self.disconnect()
    
    # ========== REPORTES ==========
    def obtener_estadisticas_diarias(self, fecha: str) -> Dict[str, Any]:
        """Obtener estadísticas diarias"""
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            # Producción del día
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_rollos,
                    SUM(peso) as total_peso,
                    AVG(peso) as promedio_peso,
                    COUNT(DISTINCT id_operario) as total_operarios
                FROM produccion 
                WHERE DATE(fecha_produccion) = ?
            ''', (fecha,))
            
            produccion = cursor.fetchone()
            
            # Desperdicios del día
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_lotes_terminados,
                    SUM(peso_desperdicio) as total_desperdicio,
                    AVG(porcentaje_desperdicio) as promedio_desperdicio
                FROM desperdicios 
                WHERE DATE(fecha_calculo) = ?
            ''', (fecha,))
            
            desperdicios = cursor.fetchone()
            
            # Operarios top del día
            cursor.execute('''
                SELECT 
                    o.codigo,
                    o.nombre,
                    SUM(p.peso) as total_producido,
                    COUNT(p.id) as total_rollos
                FROM produccion p
                JOIN operarios o ON p.id_operario = o.id
                WHERE DATE(p.fecha_produccion) = ?
                GROUP BY p.id_operario
                ORDER BY total_producido DESC
                LIMIT 3
            ''', (fecha,))
            
            operarios_top = cursor.fetchall()
            
            return {
                'fecha': fecha,
                'produccion': {
                    'total_rollos': produccion['total_rollos'] or 0,
                    'total_peso': produccion['total_peso'] or 0,
                    'promedio_peso': produccion['promedio_peso'] or 0,
                    'total_operarios': produccion['total_operarios'] or 0
                },
                'desperdicios': {
                    'total_lotes_terminados': desperdicios['total_lotes_terminados'] or 0,
                    'total_desperdicio': desperdicios['total_desperdicio'] or 0,
                    'promedio_desperdicio': desperdicios['promedio_desperdicio'] or 0
                },
                'operarios_top': [dict(row) for row in operarios_top]
            }
            
        except sqlite3.Error as e:
            print(f"Error obteniendo estadísticas: {e}")
            return {}
        finally:
            self.disconnect()