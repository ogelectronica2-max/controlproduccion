"""
Ventana completa de registro de producción
"""
import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from typing import Optional, List, Dict, Any
import io
from PIL import Image, ImageTk

from src.database.models import Produccion, TipoPapel, TipoHilo
from src.database.db_operations import DBOperations
from src.modules.production_manager import ProductionManager
from src.modules.barcode_generator import BarcodeGenerator

class ProductionWindow:
    def __init__(self, parent, db_operations: DBOperations):
        self.parent = parent
        self.db = db_operations
        self.production_manager = ProductionManager(db_operations)
        self.barcode_generator = BarcodeGenerator()
        
        self.window = ctk.CTkToplevel(parent)
        self.window.title("⚙️ Registro de Producción - Entorchado")
        self.window.geometry("1100x750")
        self.window.transient(parent)
        self.window.grab_set()
        
        # Variables
        self.operarios = []
        self.maquinas = []
        self.materia_prima_disponible = []
        self.barcode_image = None
        self.current_barcode_data = None
        
        self.setup_ui()
        self.cargar_datos_iniciales()
    
    def setup_ui(self):
        """Configurar interfaz completa"""
        # Frame principal
        main_frame = ctk.CTkFrame(self.window)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        title_label = ctk.CTkLabel(
            main_frame,
            text="⚙️ REGISTRO DE PRODUCCIÓN - ENTORCHADO",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Dividir en dos columnas principales
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)
        
        # Columna izquierda - Formulario
        left_frame = ctk.CTkFrame(main_frame)
        left_frame.grid(row=1, column=0, padx=(0, 10), pady=10, sticky="nsew")
        
        # Columna derecha - Vista previa y código de barras
        right_frame = ctk.CTkFrame(main_frame)
        right_frame.grid(row=1, column=1, padx=(10, 0), pady=10, sticky="nsew")
        
        # Configurar formulario
        self.setup_formulario(left_frame)
        
        # Configurar vista previa
        self.setup_vista_previa(right_frame)
    
    def setup_formulario(self, parent):
        """Configurar formulario de producción"""
        # Frame con scroll
        scroll_frame = ctk.CTkScrollableFrame(parent)
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            scroll_frame,
            text="📝 Datos del Rollo de Hilo",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(0, 20))
        
        # Materia Prima
        ctk.CTkLabel(
            scroll_frame,
            text="Materia Prima*:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", pady=(5, 0))
        
        self.materia_prima_combo = ctk.CTkComboBox(
            scroll_frame,
            values=[],
            width=300,
            state="readonly",
            command=self.on_materia_prima_selected
        )
        self.materia_prima_combo.pack(pady=(0, 10))
        
        # Información de materia prima seleccionada
        self.info_mp_frame = ctk.CTkFrame(scroll_frame, fg_color="#E3F2FD")
        self.info_mp_label = ctk.CTkLabel(
            self.info_mp_frame,
            text="Seleccione un lote de materia prima",
            text_color="#1565C0",
            font=ctk.CTkFont(size=12)
        )
        self.info_mp_label.pack(padx=10, pady=5)
        self.info_mp_frame.pack(fill="x", pady=(0, 10))
        
        # Tipo de Papel (se auto-selecciona según materia prima)
        ctk.CTkLabel(
            scroll_frame,
            text="Tipo de Papel*:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", pady=(5, 0))
        
        self.tipo_papel_combo = ctk.CTkComboBox(
            scroll_frame,
            values=["blanco", "marrón"],
            width=300,
            state="readonly"
        )
        self.tipo_papel_combo.pack(pady=(0, 10))
        
        # Tipo de Hilo
        ctk.CTkLabel(
            scroll_frame,
            text="Tipo de Hilo*:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", pady=(5, 0))
        
        self.tipo_hilo_combo = ctk.CTkComboBox(
            scroll_frame,
            values=["Z", "S"],
            width=300,
            state="readonly"
        )
        self.tipo_hilo_combo.set("Z")
        self.tipo_hilo_combo.pack(pady=(0, 10))
        
        # Peso del Rollo
        ctk.CTkLabel(
            scroll_frame,
            text="Peso del Rollo (libras)*:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", pady=(5, 0))
        
        self.peso_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        self.peso_frame.pack(pady=(0, 10), fill="x")
        
        self.peso_entry = ctk.CTkEntry(
            self.peso_frame,
            width=200,
            placeholder_text="Ej: 25.5"
        )
        self.peso_entry.pack(side="left")
        
        ctk.CTkLabel(
            self.peso_frame,
            text="lb",
            font=ctk.CTkFont(size=12)
        ).pack(side="left", padx=10)
        
        # Operario
        ctk.CTkLabel(
            scroll_frame,
            text="Operario*:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", pady=(5, 0))
        
        self.operario_combo = ctk.CTkComboBox(
            scroll_frame,
            values=[],
            width=300,
            state="readonly"
        )
        self.operario_combo.pack(pady=(0, 10))
        
        # Máquina
        ctk.CTkLabel(
            scroll_frame,
            text="Máquina*:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", pady=(5, 0))
        
        self.maquina_combo = ctk.CTkComboBox(
            scroll_frame,
            values=[],
            width=300,
            state="readonly"
        )
        self.maquina_combo.pack(pady=(0, 10))
        
        # Observaciones
        ctk.CTkLabel(
            scroll_frame,
            text="Observaciones:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", pady=(5, 0))
        
        self.observaciones_text = ctk.CTkTextbox(
            scroll_frame,
            width=300,
            height=80
        )
        self.observaciones_text.pack(pady=(0, 20))
        
        # Botones del formulario
        button_frame = ctk.CTkFrame(scroll_frame)
        button_frame.pack(fill="x", pady=(10, 0))
        
        ctk.CTkButton(
            button_frame,
            text="🏭 Registrar Producción",
            command=self.registrar_produccion,
            width=200,
            height=45,
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            button_frame,
            text="🔄 Limpiar",
            command=self.limpiar_formulario,
            width=120,
            height=45
        ).pack(side="right", padx=5)
    
    def setup_vista_previa(self, parent):
        """Configurar área de vista previa"""
        # Frame principal
        main_frame = ctk.CTkFrame(parent)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            main_frame,
            text="📊 Vista Previa del Código de Barras",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(0, 20))
        
        # Frame para código de barras
        self.barcode_container = ctk.CTkFrame(main_frame, width=350, height=200)
        self.barcode_container.pack(pady=10)
        self.barcode_container.pack_propagate(False)
        
        self.barcode_label = ctk.CTkLabel(
            self.barcode_container,
            text="Se generará después del registro",
            text_color="#757575",
            font=ctk.CTkFont(size=12, slant="italic")
        )
        self.barcode_label.pack(expand=True)
        
        # Información del código de barras
        info_frame = ctk.CTkFrame(main_frame)
        info_frame.pack(fill="x", pady=10)
        
        self.info_barcode_text = ctk.CTkTextbox(info_frame, height=150, width=350)
        self.info_barcode_text.pack(padx=10, pady=10)
        self.info_barcode_text.insert("1.0", "Información del código de barras:\n")
        self.info_barcode_text.insert("2.0", "────────────────────────────\n")
        self.info_barcode_text.insert("3.0", "• Tipo papel: --\n")
        self.info_barcode_text.insert("4.0", "• Tipo hilo: --\n")
        self.info_barcode_text.insert("5.0", "• Operario: --\n")
        self.info_barcode_text.insert("6.0", "• Máquina: --\n")
        self.info_barcode_text.insert("7.0", "• Fecha: --\n")
        self.info_barcode_text.insert("8.0", "• Peso: -- lb\n")
        self.info_barcode_text.configure(state="disabled")
        
        # Botones de acción
        action_frame = ctk.CTkFrame(main_frame)
        action_frame.pack(fill="x", pady=(20, 0))
        
        ctk.CTkButton(
            action_frame,
            text="🖨️ Imprimir Etiqueta",
            command=self.imprimir_etiqueta,
            width=160,
            height=40
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            action_frame,
            text="💾 Guardar Imagen",
            command=self.guardar_imagen,
            width=160,
            height=40
        ).pack(side="right", padx=5)
        
        # Producción reciente
        recent_frame = ctk.CTkFrame(main_frame)
        recent_frame.pack(fill="both", expand=True, pady=(20, 0))
        
        ctk.CTkLabel(
            recent_frame,
            text="📋 Producción Reciente",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=(10, 5))
        
        # Treeview para producción reciente
        columns = ("Código", "Peso", "Operario", "Hora")
        self.recent_tree = ttk.Treeview(
            recent_frame,
            columns=columns,
            show="headings",
            height=5
        )
        
        column_widths = [120, 80, 100, 80]
        for col, width in zip(columns, column_widths):
            self.recent_tree.heading(col, text=col)
            self.recent_tree.column(col, width=width, minwidth=50)
        
        vsb = ttk.Scrollbar(recent_frame, orient="vertical", command=self.recent_tree.yview)
        self.recent_tree.configure(yscrollcommand=vsb.set)
        
        self.recent_tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=(0, 10))
        vsb.pack(side="right", fill="y", padx=(0, 10), pady=(0, 10))
    
    def cargar_datos_iniciales(self):
        """Cargar datos iniciales de operarios, máquinas y materia prima"""
        try:
            # Cargar operarios activos
            self.operarios = self.db.obtener_operarios(solo_activos=True)
            operarios_list = [f"{op['codigo']} - {op['nombre']}" for op in self.operarios]
            self.operario_combo.configure(values=operarios_list)
            
            # Cargar máquinas activas
            self.maquinas = self.db.obtener_maquinas(solo_activas=True)
            maquinas_list = [f"{mq['numero']} - {mq['descripcion']}" for mq in self.maquinas]
            self.maquina_combo.configure(values=maquinas_list)
            
            # Cargar materia prima disponible
            self.cargar_materia_prima_disponible()
            
            # Cargar producción reciente
            self.cargar_produccion_reciente()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando datos iniciales: {str(e)}")
    
    def cargar_materia_prima_disponible(self):
        """Cargar materia prima disponible"""
        try:
            self.materia_prima_disponible = self.db.obtener_materia_prima(
                estado='disponible',
                solo_activos=True
            )
            
            mp_list = []
            for mp in self.materia_prima_disponible:
                item = f"{mp['codigo_lote']} - {mp['tipo_papel']} ({mp['peso_actual']:.1f} lb)"
                mp_list.append(item)
            
            self.materia_prima_combo.configure(values=mp_list)
            
        except Exception as e:
            print(f"Error cargando materia prima: {str(e)}")
    
    def cargar_produccion_reciente(self):
        """Cargar producción reciente"""
        try:
            # Obtener producción de hoy
            hoy = datetime.now().strftime("%Y-%m-%d")
            produccion_hoy = self.db.obtener_produccion(
                fecha_inicio=hoy,
                fecha_fin=hoy
            )
            
            # Limpiar treeview
            for item in self.recent_tree.get_children():
                self.recent_tree.delete(item)
            
            # Insertar últimas 10 producciones
            for p in produccion_hoy[:10]:
                hora = p['fecha_produccion'].split()[1][:5] if ' ' in p['fecha_produccion'] else ''
                self.recent_tree.insert("", "end", values=(
                    p['codigo_barras'][:15] + "...",
                    f"{p['peso']:.1f} lb",
                    p['operario_codigo'],
                    hora
                ))
        
        except Exception as e:
            print(f"Error cargando producción reciente: {str(e)}")
    
    def on_materia_prima_selected(self, choice):
        """Evento al seleccionar materia prima"""
        if choice:
            # Extraer código de lote
            lote_codigo = choice.split(" - ")[0]
            
            # Buscar materia prima seleccionada
            mp_seleccionada = None
            for mp in self.materia_prima_disponible:
                if mp['codigo_lote'] == lote_codigo:
                    mp_seleccionada = mp
                    break
            
            if mp_seleccionada:
                # Actualizar tipo de papel
                self.tipo_papel_combo.set(mp_seleccionada['tipo_papel'])
                
                # Actualizar información
                self.info_mp_label.configure(
                    text=f"Lote: {mp_seleccionada['codigo_lote']}\n"
                         f"Peso disponible: {mp_seleccionada['peso_actual']:.1f} lb\n"
                         f"Tipo: {mp_seleccionada['tipo_papel']}"
                )
                
                # Sugerir peso máximo
                peso_max_sugerido = min(mp_seleccionada['peso_actual'], 50.0)
                self.peso_entry.delete(0, "end")
                self.peso_entry.insert(0, f"{peso_max_sugerido:.1f}")
    
    def validar_formulario(self) -> Dict[str, Any]:
        """Validar formulario y extraer datos"""
        datos = {}
        
        # Materia prima
        mp_selected = self.materia_prima_combo.get()
        if not mp_selected:
            messagebox.showerror("Error", "Seleccione materia prima")
            return None
        
        lote_codigo = mp_selected.split(" - ")[0]
        mp_seleccionada = None
        for mp in self.materia_prima_disponible:
            if mp['codigo_lote'] == lote_codigo:
                mp_seleccionada = mp
                break
        
        if not mp_seleccionada:
            messagebox.showerror("Error", "Materia prima no encontrada")
            return None
        
        datos['id_materia_prima'] = mp_seleccionada['id']
        datos['lote_codigo'] = mp_seleccionada['codigo_lote']
        
        # Tipo de papel
        tipo_papel = self.tipo_papel_combo.get()
        if not tipo_papel:
            messagebox.showerror("Error", "Seleccione tipo de papel")
            return None
        datos['tipo_papel'] = tipo_papel
        
        # Tipo de hilo
        tipo_hilo = self.tipo_hilo_combo.get()
        if not tipo_hilo:
            messagebox.showerror("Error", "Seleccione tipo de hilo")
            return None
        datos['tipo_hilo'] = tipo_hilo
        
        # Peso
        peso_str = self.peso_entry.get().strip()
        if not peso_str:
            messagebox.showerror("Error", "Ingrese el peso del rollo")
            return None
        
        try:
            peso = float(peso_str)
            if peso <= 0:
                messagebox.showerror("Error", "El peso debe ser mayor que cero")
                return None
            if peso > mp_seleccionada['peso_actual']:
                messagebox.showerror("Error", 
                    f"Peso insuficiente en el lote. Disponible: {mp_seleccionada['peso_actual']:.1f} lb")
                return None
            datos['peso'] = peso
        except ValueError:
            messagebox.showerror("Error", "El peso debe ser un número válido")
            return None
        
        # Operario
        operario_selected = self.operario_combo.get()
        if not operario_selected:
            messagebox.showerror("Error", "Seleccione operario")
            return None
        
        operario_codigo = operario_selected.split(" - ")[0]
        operario_seleccionado = None
        for op in self.operarios:
            if op['codigo'] == operario_codigo:
                operario_seleccionado = op
                break
        
        if not operario_seleccionado:
            messagebox.showerror("Error", "Operario no encontrado")
            return None
        
        datos['id_operario'] = operario_seleccionado['id']
        datos['operario_codigo'] = operario_seleccionado['codigo']
        datos['operario_nombre'] = operario_seleccionado['nombre']
        
        # Máquina
        maquina_selected = self.maquina_combo.get()
        if not maquina_selected:
            messagebox.showerror("Error", "Seleccione máquina")
            return None
        
        maquina_numero = maquina_selected.split(" - ")[0]
        maquina_seleccionada = None
        for mq in self.maquinas:
            if mq['numero'] == maquina_numero:
                maquina_seleccionada = mq
                break
        
        if not maquina_seleccionada:
            messagebox.showerror("Error", "Máquina no encontrada")
            return None
        
        datos['id_maquina'] = maquina_seleccionada['id']
        datos['maquina_numero'] = maquina_seleccionada['numero']
        datos['maquina_descripcion'] = maquina_seleccionada['descripcion']
        
        # Observaciones
        datos['observaciones'] = self.observaciones_text.get("1.0", "end-1c").strip()
        
        return datos
    
    def registrar_produccion(self):
        """Registrar nueva producción"""
        try:
            # Validar y obtener datos
            datos = self.validar_formulario()
            if not datos:
                return
            
            # Registrar producción
            resultado = self.production_manager.registrar_produccion(datos)
            
            if resultado['success']:
                # Mostrar mensaje de éxito
                messagebox.showinfo("Éxito", 
                    f"✅ Producción registrada exitosamente!\n\n"
                    f"Código de barras: {resultado['codigo_barras']}\n"
                    f"Peso: {resultado['datos']['peso']} lb\n"
                    f"Operario: {resultado['datos']['operario']}\n"
                    f"Máquina: {resultado['datos']['maquina']}")
                
                # Guardar datos para mostrar en vista previa
                self.current_barcode_data = resultado
                
                # Actualizar vista previa
                self.actualizar_vista_previa(resultado)
                
                # Limpiar formulario
                self.limpiar_formulario()
                
                # Actualizar datos
                self.cargar_materia_prima_disponible()
                self.cargar_produccion_reciente()
                
            else:
                messagebox.showerror("Error", resultado['error'])
        
        except Exception as e:
            messagebox.showerror("Error", f"Error registrando producción: {str(e)}")
    
    def actualizar_vista_previa(self, resultado: Dict[str, Any]):
        """Actualizar vista previa con el código de barras generado"""
        try:
            # Convertir imagen PIL a PhotoImage para tkinter
            imagen_pil = resultado['imagen']
            
            # Redimensionar para mostrar
            imagen_pil.thumbnail((350, 150))
            
            # Convertir a PhotoImage
            self.barcode_image = ImageTk.PhotoImage(imagen_pil)
            
            # Mostrar en label
            self.barcode_label.configure(image=self.barcode_image, text="")
            
            # Actualizar información
            datos = resultado['datos']
            self.info_barcode_text.configure(state="normal")
            self.info_barcode_text.delete("1.0", "end")
            self.info_barcode_text.insert("1.0", 
                f"Información del código de barras:\n"
                f"────────────────────────────\n"
                f"• Código: {resultado['codigo_barras']}\n"
                f"• Tipo papel: {datos['tipo_papel']}\n"
                f"• Tipo hilo: {datos['tipo_hilo']}\n"
                f"• Peso: {datos['peso']} lb\n"
                f"• Operario: {datos['operario']}\n"
                f"• Máquina: {datos['maquina']}\n"
                f"• Lote MP: {datos['materia_prima']}\n"
                f"• Fecha: {datos['fecha']}"
            )
            self.info_barcode_text.configure(state="disabled")
        
        except Exception as e:
            print(f"Error actualizando vista previa: {str(e)}")
    
    def limpiar_formulario(self):
        """Limpiar formulario de producción"""
        self.materia_prima_combo.set("")
        self.tipo_papel_combo.set("")
        self.tipo_hilo_combo.set("Z")
        self.peso_entry.delete(0, "end")
        self.operario_combo.set("")
        self.maquina_combo.set("")
        self.observaciones_text.delete("1.0", "end")
        self.info_mp_label.configure(text="Seleccione un lote de materia prima")
    
    def imprimir_etiqueta(self):
        """Imprimir etiqueta del código de barras"""
        if not self.current_barcode_data:
            messagebox.showwarning("Advertencia", "No hay código de barras para imprimir")
            return
        
        try:
            # Generar etiqueta completa
            datos_completos = {
                'tipo_papel': self.current_barcode_data['datos']['tipo_papel'],
                'tipo_hilo': self.current_barcode_data['datos']['tipo_hilo'],
                'peso': self.current_barcode_data['datos']['peso'],
                'operario_codigo': self.current_barcode_data['datos']['operario'].split(" (")[0],
                'operario_nombre': self.current_barcode_data['datos']['operario'],
                'maquina_numero': self.current_barcode_data['datos']['maquina'],
                'lote_codigo': self.current_barcode_data['datos']['materia_prima']
            }
            
            imagen_etiqueta, metadatos = self.barcode_generator.generar_codigo_completo(datos_completos)
            
            # Guardar etiqueta
            filepath = self.barcode_generator.guardar_etiqueta(
                imagen_etiqueta,
                self.current_barcode_data['codigo_barras']
            )
            
            # Preguntar si imprimir
            if messagebox.askyesno("Imprimir", 
                f"Etiqueta guardada en:\n{filepath}\n\n¿Desea imprimirla?"):
                
                self.barcode_generator.imprimir_etiqueta(imagen_etiqueta)
                messagebox.showinfo("Éxito", "Etiqueta enviada a impresión")
        
        except Exception as e:
            messagebox.showerror("Error", f"Error imprimiendo etiqueta: {str(e)}")
    
    def guardar_imagen(self):
        """Guardar imagen del código de barras"""
        if not self.current_barcode_data:
            messagebox.showwarning("Advertencia", "No hay código de barras para guardar")
            return
        
        try:
            filepath = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
                initialfile=f"barcode_{self.current_barcode_data['codigo_barras']}.png"
            )
            
            if filepath:
                self.current_barcode_data['imagen'].save(filepath, "PNG")
                messagebox.showinfo("Éxito", f"Imagen guardada en:\n{filepath}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Error guardando imagen: {str(e)}")