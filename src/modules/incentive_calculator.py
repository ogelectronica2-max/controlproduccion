"""
Calculadora completa de incentivos
"""
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import calendar

from src.database.db_operations import DBOperations

class IncentiveCalculator:
    def __init__(self, db_operations: DBOperations):
        self.db = db_operations
    
    def calcular_incentivos_mensuales(self, periodo: str) -> Dict[str, Any]:
        """Calcular incentivos para todos los operarios en un período mensual"""
        try:
            # Validar formato de período (YYYY-MM)
            try:
                datetime.strptime(periodo + "-01", "%Y-%m-%d")
            except ValueError:
                return {'success': False, 'error': 'Formato de período inválido. Use YYYY-MM'}
            
            # Obtener todos los operarios activos
            operarios = self.db.obtener_operarios(solo_activos=True)
            
            if not operarios:
                return {'success': False, 'error': 'No hay operarios activos'}
            
            resultados = []
            total_incentivos = 0
            total_produccion = 0
            
            for operario in operarios:
                # Calcular incentivo para este operario
                resultado = self.db.calcular_incentivos_operario(
                    operario['id'],
                    periodo
                )
                
                if resultado:
                    resultados.append(resultado)
                    total_incentivos += resultado['incentivo_calculado']
                    total_produccion += resultado['total_producido']
            
            if not resultados:
                return {'success': False, 'error': 'No se calcularon incentivos'}
            
            # Ordenar por incentivo (de mayor a menor)
            resultados_ordenados = sorted(
                resultados,
                key=lambda x: x['incentivo_calculado'],
                reverse=True
            )
            
            # Obtener configuración
            config = self.db.obtener_configuracion()
            iva_porcentaje = float(config.get('iva_porcentaje', 18))
            
            # Calcular impuestos
            iva_total = total_incentivos * (iva_porcentaje / 100)
            total_neto = total_incentivos - iva_total
            
            return {
                'success': True,
                'periodo': periodo,
                'resultados': resultados_ordenados,
                'resumen': {
                    'total_operarios': len(resultados),
                    'total_produccion': total_produccion,
                    'total_incentivos_bruto': total_incentivos,
                    'iva_porcentaje': iva_porcentaje,
                    'iva_total': iva_total,
                    'total_incentivos_neto': total_neto
                },
                'operario_top': resultados_ordenados[0] if resultados_ordenados else None
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def generar_reporte_incentivos(self, periodo: str) -> Dict[str, Any]:
        """Generar reporte detallado de incentivos"""
        try:
            # Calcular incentivos
            resultado = self.calcular_incentivos_mensuales(periodo)
            
            if not resultado['success']:
                return resultado
            
            # Análisis adicional
            resultados = resultado['resultados']
            
            # Estadísticas
            if resultados:
                incentivos = [r['incentivo_calculado'] for r in resultados]
                producciones = [r['total_producido'] for r in resultados]
                
                estadisticas = {
                    'promedio_incentivo': sum(incentivos) / len(incentivos),
                    'maximo_incentivo': max(incentivos),
                    'minimo_incentivo': min(incentivos),
                    'promedio_produccion': sum(producciones) / len(producciones),
                    'variacion_produccion': (max(producciones) - min(producciones)) / max(producciones) * 100
                }
                
                # Identificar outliers (menos del 50% del promedio)
                promedio_produccion = estadisticas['promedio_produccion']
                operarios_bajo_rendimiento = [
                    r for r in resultados 
                    if r['total_producido'] < promedio_produccion * 0.5
                ]
                
                # Mejores operarios (más del 150% del promedio)
                operarios_destacados = [
                    r for r in resultados 
                    if r['total_producido'] > promedio_produccion * 1.5
                ]
                
                resultado['analisis'] = {
                    'estadisticas': estadisticas,
                    'operarios_bajo_rendimiento': operarios_bajo_rendimiento,
                    'operarios_destacados': operarios_destacados,
                    'total_operarios_analizados': len(resultados)
                }
            
            return resultado
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def proyectar_incentivos(self, id_operario: int, dias_proyectados: int = 30) -> Dict[str, Any]:
        """Proyectar incentivos futuros basado en rendimiento histórico"""
        try:
            # Obtener datos del operario
            operarios = self.db.obtener_operarios()
            operario = next((op for op in operarios if op['id'] == id_operario), None)
            
            if not operario:
                return {'success': False, 'error': 'Operario no encontrado'}
            
            # Obtener producción de los últimos 30 días
            fecha_fin = datetime.now()
            fecha_inicio = fecha_fin - timedelta(days=30)
            
            produccion_reciente = self.db.obtener_produccion(
                fecha_inicio=fecha_inicio.strftime("%Y-%m-%d"),
                fecha_fin=fecha_fin.strftime("%Y-%m-%d"),
                id_operario=id_operario
            )
            
            if not produccion_reciente:
                return {
                    'success': True,
                    'advertencia': 'No hay datos históricos de producción',
                    'proyeccion': 0
                }
            
            # Calcular producción diaria promedio
            pesos_diarios = {}
            for p in produccion_reciente:
                fecha = p['fecha_produccion'].split()[0]  # Solo fecha
                if fecha not in pesos_diarios:
                    pesos_diarios[fecha] = 0
                pesos_diarios[fecha] += p['peso']
            
            dias_con_produccion = len(pesos_diarios)
            if dias_con_produccion == 0:
                return {'success': False, 'error': 'No hay días con producción registrada'}
            
            promedio_diario = sum(pesos_diarios.values()) / dias_con_produccion
            
            # Proyectar
            produccion_proyectada = promedio_diario * dias_proyectados
            incentivo_proyectado = produccion_proyectada * operario['tasa_incentivo']
            
            # Configuración
            config = self.db.obtener_configuracion()
            meta_diaria = float(config.get('meta_diaria_operario', 100))
            
            # Evaluar rendimiento
            rendimiento = (promedio_diario / meta_diaria) * 100
            evaluacion = "Excelente" if rendimiento > 120 else "Bueno" if rendimiento > 100 else "Regular"
            
            return {
                'success': True,
                'operario': {
                    'codigo': operario['codigo'],
                    'nombre': operario['nombre'],
                    'tasa_incentivo': operario['tasa_incentivo']
                },
                'historico': {
                    'dias_analizados': dias_con_produccion,
                    'produccion_total_30d': sum(pesos_diarios.values()),
                    'promedio_diario': promedio_diario,
                    'maximo_diario': max(pesos_diarios.values()) if pesos_diarios else 0,
                    'minimo_diario': min(pesos_diarios.values()) if pesos_diarios else 0
                },
                'proyeccion': {
                    'dias_proyectados': dias_proyectados,
                    'produccion_proyectada': produccion_proyectada,
                    'incentivo_proyectado': incentivo_proyectado,
                    'rendimiento_porcentaje': rendimiento,
                    'evaluacion': evaluacion,
                    'meta_diaria': meta_diaria
                }
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}