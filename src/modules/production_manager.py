"""
Gestor completo de producción
"""
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
import barcode
from barcode.writer import ImageWriter
from PIL import Image
import io

from src.database.models import *
from src.database.db_operations import DBOperations

class ProductionManager:
    def __init__(self, db_operations: DBOperations):
        self.db = db_operations
    
    def generar_codigo_barras(self, datos: Dict[str, Any]) -> Tuple[str, Image.Image]:
        """Generar código de barras con imagen"""
        try:
            # Crear estructura del código
            # Formato: TP-TH-OP-MQ-YYYYMMDDHHMMSS-UUID(8)
            tipo_papel_code = "B" if datos['tipo_papel'] == "blanco" else "M"
            tipo_hilo_code = datos['tipo_hilo']
            operario_code = datos['operario_codigo'].replace("OP-", "")
            maquina_code = datos['maquina_numero'].replace("MQ-", "")
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            unique_id = str(uuid.uuid4())[:8].upper()
            
            codigo = f"{tipo_papel_code}{tipo_hilo_code}-{operario_code}-{maquina_code}-{timestamp}-{unique_id}"
            
            # Generar código de barras Code128
            code128 = barcode.get('code128', codigo, writer=ImageWriter())
            
            # Crear imagen en memoria
            buffer = io.BytesIO()
            code128.write(buffer)
            
            # Convertir a imagen PIL
            buffer.seek(0)
            img = Image.open(buffer)
            
            return codigo, img
            
        except Exception as e:
            print(f"Error generando código de barras: {e}")
            raise
    
    def registrar_produccion(self, datos: Dict[str, Any]) -> Dict[str, Any]:
        """Registrar nueva producción con validaciones"""
        try:
            # Validaciones básicas
            if datos['peso'] <= 0:
                return {'success': False, 'error': 'El peso debe ser mayor que cero'}
            
            # Obtener configuración
            config = self.db.obtener_configuracion()
            peso_minimo = float(config.get('peso_minimo_rollo', 5))
            peso_maximo = float(config.get('peso_maximo_rollo', 50))
            
            if datos['peso'] < peso_minimo:
                return {'success': False, 'error': f'El peso mínimo permitido es {peso_minimo} lb'}
            
            if datos['peso'] > peso_maximo:
                return {'success': False, 'error': f'El peso máximo permitido es {peso_maximo} lb'}
            
            # Verificar que la materia prima tenga suficiente peso
            materia_prima = self.db.obtener_materia_prima(
                estado='disponible',
                tipo_papel=datos['tipo_papel']
            )
            
            mp_disponible = None
            for mp in materia_prima:
                if mp['peso_actual'] >= datos['peso']:
                    mp_disponible = mp
                    break
            
            if not mp_disponible:
                return {'success': False, 'error': 'No hay materia prima disponible con suficiente peso'}
            
            # Obtener información del operario y máquina
            operarios = self.db.obtener_operarios()
            maquinas = self.db.obtener_maquinas()
            
            operario = next((op for op in operarios if op['id'] == datos['id_operario']), None)
            maquina = next((mq for mq in maquinas if mq['id'] == datos['id_maquina']), None)
            
            if not operario:
                return {'success': False, 'error': 'Operario no encontrado'}
            
            if not maquina:
                return {'success': False, 'error': 'Máquina no encontrada'}
            
            # Generar código de barras
            datos_barcode = {
                'tipo_papel': datos['tipo_papel'],
                'tipo_hilo': datos['tipo_hilo'],
                'operario_codigo': operario['codigo'],
                'maquina_numero': maquina['numero']
            }
            
            codigo_barras, imagen_barcode = self.generar_codigo_barras(datos_barcode)
            
            # Crear objeto Producción
            produccion = Produccion(
                codigo_barras=codigo_barras,
                tipo_papel=datos['tipo_papel'],
                tipo_hilo=datos['tipo_hilo'],
                peso=datos['peso'],
                id_operario=datos['id_operario'],
                id_maquina=datos['id_maquina'],
                id_materia_prima=mp_disponible['id'],
                observaciones=datos.get('observaciones', '')
            )
            
            # Guardar en base de datos
            produccion_id = self.db.crear_produccion(produccion)
            
            if produccion_id:
                # Guardar imagen del código de barras
                self.guardar_imagen_barcode(imagen_barcode, codigo_barras)
                
                return {
                    'success': True,
                    'id': produccion_id,
                    'codigo_barras': codigo_barras,
                    'imagen': imagen_barcode,
                    'datos': {
                        'tipo_papel': datos['tipo_papel'],
                        'tipo_hilo': datos['tipo_hilo'],
                        'peso': datos['peso'],
                        'operario': operario['nombre'],
                        'maquina': maquina['numero'],
                        'materia_prima': mp_disponible['codigo_lote'],
                        'fecha': datetime.now().strftime("%Y-%m-%d %H:%M")
                    }
                }
            else:
                return {'success': False, 'error': 'Error al guardar en base de datos'}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def guardar_imagen_barcode(self, imagen: Image.Image, codigo: str):
        """Guardar imagen del código de barras en disco"""
        try:
            from pathlib import Path
            
            # Crear directorio si no existe
            barcode_dir = Path("barcodes")
            barcode_dir.mkdir(exist_ok=True)
            
            # Guardar imagen
            image_path = barcode_dir / f"{codigo}.png"
            imagen.save(image_path, "PNG")
            
        except Exception as e:
            print(f"Error guardando imagen: {e}")
    
    def obtener_produccion_hoy(self) -> List[Dict]:
        """Obtener producción del día actual"""
        hoy = datetime.now().strftime("%Y-%m-%d")
        return self.db.obtener_produccion(fecha_inicio=hoy, fecha_fin=hoy)
    
    def obtener_resumen_produccion(self, fecha_inicio: str, fecha_fin: str) -> Dict[str, Any]:
        """Obtener resumen de producción por operario"""
        try:
            produccion = self.db.obtener_produccion(fecha_inicio, fecha_fin)
            
            if not produccion:
                return {}
            
            # Agrupar por operario
            resumen = {}
            for p in produccion:
                operario_id = p['id_operario']
                if operario_id not in resumen:
                    resumen[operario_id] = {
                        'operario_nombre': p['operario_nombre'],
                        'operario_codigo': p['operario_codigo'],
                        'total_peso': 0,
                        'total_rollos': 0,
                        'detalles': []
                    }
                
                resumen[operario_id]['total_peso'] += p['peso']
                resumen[operario_id]['total_rollos'] += 1
                resumen[operario_id]['detalles'].append({
                    'codigo_barras': p['codigo_barras'],
                    'peso': p['peso'],
                    'tipo_hilo': p['tipo_hilo'],
                    'maquina': p['maquina_numero'],
                    'fecha': p['fecha_produccion']
                })
            
            return resumen
            
        except Exception as e:
            print(f"Error obteniendo resumen: {e}")
            return {}