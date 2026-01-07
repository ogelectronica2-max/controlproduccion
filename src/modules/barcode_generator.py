"""
Generador completo de códigos de barras
"""
import barcode
from barcode.writer import ImageWriter
from PIL import Image, ImageDraw, ImageFont
import io
import os
from datetime import datetime
from typing import Dict, Any, Tuple, Optional
from pathlib import Path

class BarcodeGenerator:
    def __init__(self):
        self.writer = ImageWriter()
        self.writer.set_options({
            'module_width': 0.3,
            'module_height': 10,
            'font_size': 12,
            'text_distance': 5,
            'quiet_zone': 5
        })
    
    def generar_codigo_completo(self, datos: Dict[str, Any]) -> Tuple[Image.Image, Dict[str, Any]]:
        """Generar código de barras con información detallada"""
        try:
            # Crear código de texto
            codigo_texto = self._crear_codigo_texto(datos)
            
            # Generar código de barras
            code128 = barcode.get('code128', codigo_texto, writer=self.writer)
            
            # Crear imagen del código
            buffer = io.BytesIO()
            code128.write(buffer)
            buffer.seek(0)
            img_codigo = Image.open(buffer)
            
            # Crear etiqueta completa con información
            img_etiqueta = self._crear_etiqueta_completa(img_codigo, datos)
            
            # Metadatos
            metadatos = {
                'codigo': codigo_texto,
                'fecha_generacion': datetime.now().isoformat(),
                'datos': datos,
                'dimensiones': img_etiqueta.size
            }
            
            return img_etiqueta, metadatos
            
        except Exception as e:
            print(f"Error generando código: {e}")
            raise
    
    def _crear_codigo_texto(self, datos: Dict[str, Any]) -> str:
        """Crear texto para el código de barras"""
        # Estructura: EMPRESA|TIPO|HILO|OP|MQ|FECHA|PESO|LOTE
        empresa = "EP"  # Empresa de Papel
        tipo_papel = "B" if datos['tipo_papel'] == "blanco" else "M"
        tipo_hilo = datos['tipo_hilo']
        operario = datos['operario_codigo'].replace("OP-", "")
        maquina = datos['maquina_numero'].replace("MQ-", "")
        fecha = datetime.now().strftime("%y%m%d%H%M")
        peso = f"{datos['peso']:05.1f}".replace(".", "")
        lote = datos.get('lote_codigo', '0000').replace("MP-", "")
        
        return f"{empresa}|{tipo_papel}|{tipo_hilo}|{operario}|{maquina}|{fecha}|{peso}|{lote}"
    
    def _crear_etiqueta_completa(self, img_codigo: Image.Image, datos: Dict[str, Any]) -> Image.Image:
        """Crear etiqueta completa con información"""
        # Dimensiones
        ancho_etiqueta = 400
        alto_etiqueta = 250
        
        # Crear imagen base
        etiqueta = Image.new('RGB', (ancho_etiqueta, alto_etiqueta), 'white')
        draw = ImageDraw.Draw(etiqueta)
        
        try:
            # Intentar cargar fuente
            font_titulo = ImageFont.truetype("arial.ttf", 16)
            font_texto = ImageFont.truetype("arial.ttf", 12)
            font_pequeno = ImageFont.truetype("arial.ttf", 10)
        except:
            # Fuentes por defecto si no hay arial
            font_titulo = ImageFont.load_default()
            font_texto = ImageFont.load_default()
            font_pequeno = ImageFont.load_default()
        
        # Encabezado
        draw.rectangle([0, 0, ancho_etiqueta, 40], fill="#2E7D32")
        draw.text((10, 10), "EMPRESA DE PAPEL S.A.", fill="white", font=font_titulo)
        draw.text((ancho_etiqueta - 100, 10), "ROLLO HILO", fill="white", font=font_titulo)
        
        # Información principal
        y_pos = 50
        info_lines = [
            f"Tipo Papel: {datos['tipo_papel'].upper()}",
            f"Tipo Hilo: {datos['tipo_hilo']}",
            f"Peso: {datos['peso']} lb",
            f"Operario: {datos['operario_nombre']} ({datos['operario_codigo']})",
            f"Máquina: {datos['maquina_numero']}",
            f"Lote: {datos.get('lote_codigo', 'N/A')}",
            f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        ]
        
        for line in info_lines:
            draw.text((20, y_pos), line, fill="black", font=font_texto)
            y_pos += 25
        
        # Código de barras (centrado)
        img_codigo.thumbnail((300, 80))
        x_codigo = (ancho_etiqueta - img_codigo.width) // 2
        etiqueta.paste(img_codigo, (x_codigo, alto_etiqueta - 100))
        
        # Código de texto debajo del código de barras
        codigo_texto = self._crear_codigo_texto(datos)
        draw.text((x_codigo, alto_etiqueta - 20), codigo_texto, fill="black", font=font_pequeno)
        
        # Borde
        draw.rectangle([0, 0, ancho_etiqueta-1, alto_etiqueta-1], outline="black", width=2)
        
        return etiqueta
    
    def guardar_etiqueta(self, imagen: Image.Image, codigo: str, formato: str = "PNG") -> str:
        """Guardar etiqueta en disco"""
        try:
            # Crear directorio
            etiquetas_dir = Path("etiquetas")
            etiquetas_dir.mkdir(exist_ok=True)
            
            # Nombre de archivo
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = etiquetas_dir / f"etiqueta_{codigo}_{fecha}.{formato.lower()}"
            
            # Guardar
            imagen.save(filename, formato.upper())
            
            return str(filename)
            
        except Exception as e:
            print(f"Error guardando etiqueta: {e}")
            raise
    
    def imprimir_etiqueta(self, imagen: Image.Image, impresora: Optional[str] = None):
        """Enviar etiqueta a impresora"""
        try:
            # Guardar temporalmente
            temp_file = "temp_etiqueta.png"
            imagen.save(temp_file, "PNG")
            
            # Comando de impresión (Windows)
            if impresora:
                import subprocess
                subprocess.run(['print', '/D:' + impresora, temp_file], shell=True)
            else:
                # Imprimir con impresora por defecto
                imagen.show()  # Esto abre en visor, en producción usaría librería de impresión
            
            # Limpiar
            os.remove(temp_file)
            
        except Exception as e:
            print(f"Error imprimiendo etiqueta: {e}")
            # Fallback: guardar y mostrar mensaje
            self.guardar_etiqueta(imagen, "impresion_fallida")
            print("Etiqueta guardada para impresión manual")