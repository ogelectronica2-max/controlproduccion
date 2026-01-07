"""
Calculadora completa de desperdicios
"""
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple
import statistics
import pandas as pd

from src.database.db_operations import DBOperations

class WasteCalculator:
    def __init__(self, db_operations: DBOperations):
        self.db = db_operations
    
    def calcular_desperdicio_completo(self, id_materia_prima: int) -> Dict[str, Any]:
        """Calcular desperdicio con análisis detallado"""
        try:
            # Obtener datos básicos del desperdicio
            resultado = self.db.calcular_desperdicio_lote(id_materia_prima)
            
            if not resultado:
                return {'success': False, 'error': 'Lote no encontrado'}
            
            # Obtener producción detallada del lote
            produccion = self.db.obtener_produccion()
            produccion_lote = [p for p in produccion if p.get('id_materia_prima') == id_materia_prima]
            
            # Análisis por operario
            analisis_operarios = {}
            for p in produccion_lote:
                operario_id = p['id_operario']
                if operario_id not in analisis_operarios:
                    analisis_operarios[operario_id] = {
                        'nombre': p['operario_nombre'],
                        'total_peso': 0,
                        'rollos': 0,
                        'promedio_peso': 0
                    }
                
                analisis_operarios[operario_id]['total_peso'] += p['peso']
                analisis_operarios[operario_id]['rollos'] += 1
            
            # Calcular promedios
            for op_id, datos in analisis_operarios.items():
                if datos['rollos'] > 0:
                    datos['promedio_peso'] = datos['total_peso'] / datos['rollos']
            
            # Análisis por tipo de hilo
            analisis_hilo = {}
            for p in produccion_lote:
                tipo_hilo = p['tipo_hilo']
                if tipo_hilo not in analisis_hilo:
                    analisis_hilo[tipo_hilo] = {
                        'total_peso': 0,
                        'rollos': 0
                    }
                
                analisis_hilo[tipo_hilo]['total_peso'] += p['peso']
                analisis_hilo[tipo_hilo]['rollos'] += 1
            
            # Obtener configuración para evaluar
            config = self.db.obtener_configuracion()
            desperdicio_max_aceptable = float(config.get('desperdicio_maximo_aceptable', 8))
            
            # Evaluar eficiencia
            porcentaje_desperdicio = resultado['desperdicio_porcentaje']
            eficiencia = 100 - porcentaje_desperdicio
            
            evaluacion = "EXCELENTE"
            color = "green"
            if porcentaje_desperdicio > desperdicio_max_aceptable:
                evaluacion = "CRÍTICO"
                color = "red"
            elif porcentaje_desperdicio > desperdicio_max_aceptable * 0.7:
                evaluacion = "REGULAR"
                color = "orange"
            elif porcentaje_desperdicio > desperdicio_max_aceptable * 0.5:
                evaluacion = "BUENO"
                color = "yellow"
            
            return {
                'success': True,
                'datos_basicos': resultado,
                'analisis_operarios': analisis_operarios,
                'analisis_hilo': analisis_hilo,
                'estadisticas': {
                    'eficiencia': eficiencia,
                    'evaluacion': evaluacion,
                    'color_evaluacion': color,
                    'peso_por_rollo_promedio': resultado['total_producido'] / len(produccion_lote) if produccion_lote else 0,
                    'total_rollos': len(produccion_lote)
                },
                'configuracion': {
                    'maximo_aceptable': desperdicio_max_aceptable,
                    'diferencia': porcentaje_desperdicio - desperdicio_max_aceptable
                }
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def generar_reporte_periodo(self, fecha_inicio: str, fecha_fin: str) -> Dict[str, Any]:
        """Generar reporte de desperdicios por período"""
        try:
            # Obtener desperdicios del período
            # (Necesitaríamos un método en DBOperations para esto)
            # Por ahora, simulamos con datos de ejemplo
            
            # En una implementación real, esto consultaría la base de datos
            reporte = {
                'periodo': f"{fecha_inicio} a {fecha_fin}",
                'total_lotes_analizados': 0,
                'total_desperdicio_lb': 0,
                'promedio_desperdicio': 0,
                'lotes_criticos': [],
                'lotes_excelentes': [],
                'tendencia': 'estable'
            }
            
            return {'success': True, 'reporte': reporte}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def obtener_recomendaciones(self, id_materia_prima: int) -> List[str]:
        """Obtener recomendaciones para reducir desperdicios"""
        recomendaciones = []
        
        try:
            resultado = self.calcular_desperdicio_completo(id_materia_prima)
            
            if not resultado['success']:
                return ["No se pudo calcular recomendaciones"]
            
            datos = resultado['datos_basicos']
            analisis = resultado['analisis_operarios']
            config = resultado['configuracion']
            
            # Recomendaciones basadas en porcentaje de desperdicio
            if datos['desperdicio_porcentaje'] > config['maximo_aceptable']:
                recomendaciones.append(
                    f"⚠️ Desperdicio crítico ({datos['desperdicio_porcentaje']:.1f}%). "
                    f"Supera el máximo aceptable de {config['maximo_aceptable']}%"
                )
                
                # Analizar operarios con menor producción
                if analisis:
                    operarios_ordenados = sorted(
                        analisis.items(),
                        key=lambda x: x[1]['total_peso']
                    )
                    
                    if len(operarios_ordenados) > 1:
                        operario_menor = operarios_ordenados[0][1]
                        recomendaciones.append(
                            f"📉 El operario {operario_menor['nombre']} tiene la menor producción "
                            f"({operario_menor['total_peso']:.1f} lb). Considerar capacitación adicional."
                        )
            
            # Recomendaciones generales
            recomendaciones.append(
                "✅ Implementar control de calidad durante el proceso de entorchado"
            )
            
            recomendaciones.append(
                "✅ Revisar calibración de máquinas regularmente"
            )
            
            recomendaciones.append(
                "✅ Capacitar operarios en técnicas de reducción de desperdicio"
            )
            
            if datos['desperdicio_porcentaje'] < 5:
                recomendaciones.append(
                    "🏆 Excelente desempeño. Mantener los procedimientos actuales"
                )
            
            return recomendaciones
            
        except Exception as e:
            return [f"Error generando recomendaciones: {str(e)}"]