"""
Modelos de datos completos
"""
from datetime import datetime
from dataclasses import dataclass, asdict
from enum import Enum
from typing import Optional, List
import json

class TipoPapel(Enum):
    BLANCO = "blanco"
    MARRON = "marrón"

class TipoHilo(Enum):
    Z = "Z"
    S = "S"

class EstadoMateriaPrima(Enum):
    DISPONIBLE = "disponible"
    EN_PROCESO = "en_proceso"
    TERMINADO = "terminado"
    DESHABILITADO = "deshabilitado"

@dataclass
class MateriaPrima:
    """Modelo para materia prima"""
    id: Optional[int] = None
    codigo_lote: str = ""
    tipo_papel: str = "blanco"
    peso_inicial: float = 0.0
    peso_actual: float = 0.0
    fecha_recepcion: datetime = None
    proveedor: str = ""
    estado: str = "disponible"
    observaciones: str = ""
    activo: bool = True
    
    def __post_init__(self):
        if self.fecha_recepcion is None:
            self.fecha_recepcion = datetime.now()
        if self.peso_actual == 0 and self.peso_inicial > 0:
            self.peso_actual = self.peso_inicial
    
    def to_dict(self):
        """Convertir a diccionario"""
        data = asdict(self)
        if self.fecha_recepcion:
            data['fecha_recepcion'] = self.fecha_recepcion.isoformat()
        return data

@dataclass
class Operario:
    """Modelo para operarios"""
    id: Optional[int] = None
    codigo: str = ""
    nombre: str = ""
    activo: bool = True
    tasa_incentivo: float = 0.0
    fecha_ingreso: datetime = None
    
    def __post_init__(self):
        if self.fecha_ingreso is None:
            self.fecha_ingreso = datetime.now()

@dataclass
class Maquina:
    """Modelo para máquinas"""
    id: Optional[int] = None
    numero: str = ""
    descripcion: str = ""
    activa: bool = True
    capacidad_maxima: Optional[float] = None
    ultimo_mantenimiento: Optional[datetime] = None

@dataclass
class Produccion:
    """Modelo para producción de rollos de hilo"""
    id: Optional[int] = None
    codigo_barras: str = ""
    tipo_papel: str = "blanco"
    tipo_hilo: str = "Z"
    peso: float = 0.0
    id_operario: int = 0
    id_maquina: int = 0
    id_materia_prima: int = 0
    fecha_produccion: datetime = None
    observaciones: str = ""
    
    def __post_init__(self):
        if self.fecha_produccion is None:
            self.fecha_produccion = datetime.now()

@dataclass
class Desperdicio:
    """Modelo para desperdicios"""
    id: Optional[int] = None
    id_materia_prima: int = 0
    peso_desperdicio: float = 0.0
    porcentaje_desperdicio: float = 0.0
    fecha_calculo: datetime = None
    observaciones: str = ""
    
    def __post_init__(self):
        if self.fecha_calculo is None:
            self.fecha_calculo = datetime.now()

@dataclass
class Incentivo:
    """Modelo para incentivos"""
    id: Optional[int] = None
    id_operario: int = 0
    periodo: str = ""  # Formato: YYYY-MM
    total_producido: float = 0.0
    incentivo_calculado: float = 0.0
    fecha_calculo: datetime = None
    pagado: bool = False
    
    def __post_init__(self):
        if self.fecha_calculo is None:
            self.fecha_calculo = datetime.now()