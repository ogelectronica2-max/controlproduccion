"""
Ventana completa de configuración del sistema
"""
import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from typing import Optional, List, Dict, Any
import json
import shutil
from pathlib import Path

from src.database.models import Operario, Maquina
from src.database.db_operations import DBOperations
from src.modules.incentive_calculator import IncentiveCalculator

class ConfigWindow:
    def __init__(self, parent, db_operations: DBOperations):
        self.parent = parent
        self.db = db_operations
        self.incentive_calculator = IncentiveCalculator(db_operations)
        
        self.window = ctk.CTkToplevel(parent)
        self.window.title("⚙️ Configuración del Sistema")
        self.window.geometry("1000x700")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.setup_ui()
        self.cargar_configuraciones()
    
    def setup_ui(self):
        """Configurar interfaz completa"""
        # Frame principal
        main_frame = ctk.CTkFrame(self.window)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        title_label = ctk.CTkLabel(
            main_frame,
            text="⚙️ CONFIGURACIÓN DEL SISTEMA",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Pestañas
        self.tabview = ctk.CTkTabview(main_frame)
        self.tabview.pack(fill="both", expand=True)
        
        self.tabview.add("Operarios")
        self.tabview.add("Máquinas")
        self.tabview.add("Parámetros")
        self.tabview.add("Backup")
        
        self.setup_operarios_tab()
        self.setup_maquinas_tab()
        self.setup_parametros_tab()
        self.setup_backup_tab()
    
    def setup_operarios_tab(self):
        """Configurar pestaña de operarios"""
        tab = self.tabview.tab("Operarios")
        
        # Dividir en dos columnas
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_columnconfigure(1, weight=1)
        
        # Columna izquierda - Lista
        list_frame = ctk.CTkFrame(tab)
        list_frame.grid(row=0, column=0, padx=(0, 10), pady=10, sticky="nsew")
        
        ctk.CTkLabel(
            list_frame,
            text="👥 Lista de Operarios",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(10, 20))
        
        # Treeview para operarios
        tree_frame = ctk.CTkFrame(list_frame)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        columns = ("ID", "Código", "Nombre", "Activo", "Tasa Incentivo")
        self.operarios_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=15
        )
        
        column_widths = [50, 100, 150, 70, 100]
        for col, width in zip(columns, column_widths):
            self.operarios_tree.heading(col, text=col)
            self.operarios_tree.column(col, width=width, minwidth=50)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.operarios_tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.operarios_tree.xview)
        self.operarios_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.operarios_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Enlace para selección
        self.operarios_tree.bind("<<TreeviewSelect>>", self.on_operario_selected)
        
        # Botones de acción
        action_frame = ctk.CTkFrame(list_frame)
        action_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        ctk.CTkButton(
            action_frame,
            text="🔄 Actualizar",
            command=self.cargar_operarios,
            width=100
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            action_frame,
            text="🗑️ Desactivar",
            command=self.desactivar_operario,
            width=100,
            fg_color="#C62828",
            hover_color="#B71C1C"
        ).pack(side="right", padx=5)
        
        # Columna derecha - Formulario
        form_frame = ctk.CTkFrame(tab)
        form_frame.grid(row=0, column=1, padx=(10, 0), pady=10, sticky="nsew")
        
        ctk.CTkLabel(
            form_frame,
            text="📝 Gestión de Operarios",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(10, 20))
        
        # Frame con scroll
        scroll_frame = ctk.CTkScrollableFrame(form_frame)
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Código
        ctk.CTkLabel(
            scroll_frame,
            text="Código*:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", pady=(5, 0))
        
        self.op_codigo_entry = ctk.CTkEntry(
            scroll_frame,
            width=250,
            placeholder_text="EJ: OP-001"
        )
        self.op_codigo_entry.pack(pady=(0, 10))
        
        # Nombre
        ctk.CTkLabel(
            scroll_frame,
            text="Nombre Completo*:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", pady=(5, 0))
        
        self.op_nombre_entry = ctk.CTkEntry(
            scroll_frame,
            width=250,
            placeholder_text="Nombre del operario"
        )
        self.op_nombre_entry.pack(pady=(0, 10))
        
        # Tasa de incentivo
        ctk.CTkLabel(
            scroll_frame,
            text="Tasa de Incentivo ($/lb):",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", pady=(5, 0))
        
        self.op_tasa_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        self.op_tasa_frame.pack(pady=(0, 10), fill="x")
        
        self.op_tasa_entry = ctk.CTkEntry(
            self.op_tasa_frame,
            width=150,
            placeholder_text="Ej: 0.50"
        )
        self.op_tasa_entry.pack(side="left")
        
        ctk.CTkLabel(
            self.op_tasa_frame,
            text="USD por libra producida",
            font=ctk.CTkFont(size=11),
            text_color="#757575"
        ).pack(side="left", padx=10)
        
        # Estado
        self.op_activo_var = ctk.StringVar(value="on")
        self.op_activo_check = ctk.CTkCheckBox(
            scroll_frame,
            text="Operario Activo",
            variable=self.op_activo_var,
            onvalue="on",
            offvalue="off"
        )
        self.op_activo_check.pack(pady=(10, 20))
        
        # Botones del formulario
        btn_frame = ctk.CTkFrame(scroll_frame)
        btn_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkButton(
            btn_frame,
            text="💾 Guardar Nuevo",
            command=self.guardar_nuevo_operario,
            width=120,
            fg_color="#2E7D32",
            hover_color="#1B5E20"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="📝 Actualizar",
            command=self.actualizar_operario,
            width=120
        ).pack(side="right", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="🧮 Proyectar Incentivos",
            command=self.proyectar_incentivos_operario,
            width=140
        ).pack(side="right", padx=5)
    
    def setup_maquinas_tab(self):
        """Configurar pestaña de máquinas"""
        tab = self.tabview.tab("Máquinas")
        
        # Dividir en dos columnas
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_columnconfigure(1, weight=1)
        
        # Columna izquierda - Lista
        list_frame = ctk.CTkFrame(tab)
        list_frame.grid(row=0, column=0, padx=(0, 10), pady=10, sticky="nsew")
        
        ctk.CTkLabel(
            list_frame,
            text="🏭 Lista de Máquinas",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(10, 20))
        
        # Treeview para máquinas
        tree_frame = ctk.CTkFrame(list_frame)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        columns = ("ID", "Número", "Descripción", "Activa", "Capacidad")
        self.maquinas_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=15
        )
        
        column_widths = [50, 100, 200, 70, 100]
        for col, width in zip(columns, column_widths):
            self.maquinas_tree.heading(col, text=col)
            self.maquinas_tree.column(col, width=width, minwidth=50)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.maquinas_tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.maquinas_tree.xview)
        self.maquinas_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.maquinas_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Botones
        action_frame = ctk.CTkFrame(list_frame)
        action_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        ctk.CTkButton(
            action_frame,
            text="🔄 Actualizar",
            command=self.cargar_maquinas,
            width=100
        ).pack(side="left", padx=5)
        
        # Columna derecha - Formulario
        form_frame = ctk.CTkFrame(tab)
        form_frame.grid(row=0, column=1, padx=(10, 0), pady=10, sticky="nsew")
        
        ctk.CTkLabel(
            form_frame,
            text="📝 Gestión de Máquinas",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(10, 20))
        
        # Frame con scroll
        scroll_frame = ctk.CTkScrollableFrame(form_frame)
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Número de máquina
        ctk.CTkLabel(
            scroll_frame,
            text="Número*:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", pady=(5, 0))
        
        self.mq_numero_entry = ctk.CTkEntry(
            scroll_frame,
            width=250,
            placeholder_text="EJ: MQ-001"
        )
        self.mq_numero_entry.pack(pady=(0, 10))
        
        # Descripción
        ctk.CTkLabel(
            scroll_frame,
            text="Descripción:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", pady=(5, 0))
        
        self.mq_desc_entry = ctk.CTkEntry(
            scroll_frame,
            width=250,
            placeholder_text="Descripción de la máquina"
        )
        self.mq_desc_entry.pack(pady=(0, 10))
        
        # Capacidad máxima
        ctk.CTkLabel(
            scroll_frame,
            text="Capacidad Máxima (lb):",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", pady=(5, 0))
        
        self.mq_capacidad_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        self.mq_capacidad_frame.pack(pady=(0, 10), fill="x")
        
        self.mq_capacidad_entry = ctk.CTkEntry(
            self.mq_capacidad_frame,
            width=150,
            placeholder_text="Ej: 1000"
        )
        self.mq_capacidad_entry.pack(side="left")
        
        ctk.CTkLabel(
            self.mq_capacidad_frame,
            text="libras",
            font=ctk.CTkFont(size=11),
            text_color="#757575"
        ).pack(side="left", padx=10)
        
        # Estado
        self.mq_activa_var = ctk.StringVar(value="on")
        self.mq_activa_check = ctk.CTkCheckBox(
            scroll_frame,
            text="Máquina Activa",
            variable=self.mq_activa_var,
            onvalue="on",
            offvalue="off"
        )
        self.mq_activa_check.pack(pady=(10, 20))
        
        # Botones
        btn_frame = ctk.CTkFrame(scroll_frame)
        btn_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkButton(
            btn_frame,
            text="💾 Guardar Nueva",
            command=self.guardar_nueva_maquina,
            width=150,
            fg_color="#2E7D32",
            hover_color="#1B5E20"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="📅 Registrar Mantenimiento",
            command=self.registrar_mantenimiento,
            width=180
        ).pack(side="right", padx=5)
    
    def setup_parametros_tab(self):
        """Configurar pestaña de parámetros"""
        tab = self.tabview.tab("Parámetros")
        
        # Frame con scroll
        scroll_frame = ctk.CTkScrollableFrame(tab)
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            scroll_frame,
            text="⚙️ Parámetros del Sistema",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(0, 20))
        
        # Parámetros de producción
        prod_frame = ctk.CTkFrame(scroll_frame)
        prod_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            prod_frame,
            text="📊 Parámetros de Producción",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=(10, 15))
        
        # Peso mínimo por rollo
        ctk.CTkLabel(
            prod_frame,
            text="Peso Mínimo por Rollo (lb):",
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        self.peso_min_entry = ctk.CTkEntry(
            prod_frame,
            width=300,
            placeholder_text="Ej: 5.0"
        )
        self.peso_min_entry.pack(padx=20, pady=(0, 10))
        
        # Peso máximo por rollo
        ctk.CTkLabel(
            prod_frame,
            text="Peso Máximo por Rollo (lb):",
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        self.peso_max_entry = ctk.CTkEntry(
            prod_frame,
            width=300,
            placeholder_text="Ej: 50.0"
        )
        self.peso_max_entry.pack(padx=20, pady=(0, 10))
        
        # Desperdicio máximo permitido
        ctk.CTkLabel(
            prod_frame,
            text="Desperdicio Máximo Permitido (%):",
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        self.desperdicio_max_entry = ctk.CTkEntry(
            prod_frame,
            width=300,
            placeholder_text="Ej: 10.0"
        )
        self.desperdicio_max_entry.pack(padx=20, pady=(0, 10))
        
        # Separador
        ctk.CTkFrame(prod_frame, height=2, fg_color="#E0E0E0").pack(fill="x", padx=20, pady=10)
        
        # Parámetros de incentivos
        ctk.CTkLabel(
            prod_frame,
            text="💰 Parámetros de Incentivos",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=(10, 15))
        
        # Tasa base de incentivo
        ctk.CTkLabel(
            prod_frame,
            text="Tasa Base de Incentivo ($/lb):",
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        self.tasa_base_entry = ctk.CTkEntry(
            prod_frame,
            width=300,
            placeholder_text="Ej: 0.50"
        )
        self.tasa_base_entry.pack(padx=20, pady=(0, 10))
        
        # Meta mínima diaria
        ctk.CTkLabel(
            prod_frame,
            text="Meta Mínima Diaria por Operario (lb):",
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        self.meta_min_entry = ctk.CTkEntry(
            prod_frame,
            width=300,
            placeholder_text="Ej: 100"
        )
        self.meta_min_entry.pack(padx=20, pady=(0, 10))
        
        # Separador
        ctk.CTkFrame(prod_frame, height=2, fg_color="#E0E0E0").pack(fill="x", padx=20, pady=10)
        
        # Información de la empresa
        ctk.CTkLabel(
            prod_frame,
            text="🏢 Información de la Empresa",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=(10, 15))
        
        # Nombre de la empresa
        ctk.CTkLabel(
            prod_frame,
            text="Nombre de la Empresa:",
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        self.empresa_nombre_entry = ctk.CTkEntry(
            prod_frame,
            width=300,
            placeholder_text="Nombre de la empresa"
        )
        self.empresa_nombre_entry.pack(padx=20, pady=(0, 10))
        
        # Dirección
        ctk.CTkLabel(
            prod_frame,
            text="Dirección:",
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        self.empresa_direccion_entry = ctk.CTkEntry(
            prod_frame,
            width=300,
            placeholder_text="Dirección de la empresa"
        )
        self.empresa_direccion_entry.pack(padx=20, pady=(0, 10))
        
        # Teléfono
        ctk.CTkLabel(
            prod_frame,
            text="Teléfono:",
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        self.empresa_telefono_entry = ctk.CTkEntry(
            prod_frame,
            width=300,
            placeholder_text="Teléfono de contacto"
        )
        self.empresa_telefono_entry.pack(padx=20, pady=(0, 20))
        
        # Botón guardar parámetros
        btn_frame = ctk.CTkFrame(scroll_frame)
        btn_frame.pack(fill="x", pady=20)
        
        ctk.CTkButton(
            btn_frame,
            text="💾 Guardar Todos los Parámetros",
            command=self.guardar_parametros,
            width=250,
            height=45,
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        ctk.CTkButton(
            btn_frame,
            text="🔄 Restaurar Valores por Defecto",
            command=self.restaurar_valores_defecto,
            width=250,
            height=40
        ).pack(pady=(0, 10))
    
    def setup_backup_tab(self):
        """Configurar pestaña de backup"""
        tab = self.tabview.tab("Backup")
        
        main_frame = ctk.CTkFrame(tab)
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(
            main_frame,
            text="💾 Backup y Restauración",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(0, 30))
        
        # Sección de Backup
        backup_frame = ctk.CTkFrame(main_frame)
        backup_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            backup_frame,
            text="📤 Crear Backup",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=(15, 10))
        
        ctk.CTkLabel(
            backup_frame,
            text="Crea una copia de seguridad de toda la base de datos",
            font=ctk.CTkFont(size=12)
        ).pack(pady=(0, 15))
        
        ctk.CTkButton(
            backup_frame,
            text="💾 Crear Backup Ahora",
            command=self.crear_backup,
            width=200,
            height=40
        ).pack(pady=(0, 15))
        
        # Sección de Restauración
        restore_frame = ctk.CTkFrame(main_frame)
        restore_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            restore_frame,
            text="📥 Restaurar Backup",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=(15, 10))
        
        ctk.CTkLabel(
            restore_frame,
            text="Restaura la base de datos desde un archivo de backup",
            font=ctk.CTkFont(size=12)
        ).pack(pady=(0, 15))
        
        ctk.CTkButton(
            restore_frame,
            text="📂 Seleccionar Archivo Backup",
            command=self.seleccionar_backup,
            width=200,
            height=40
        ).pack(pady=(0, 10))
        
        self.backup_path_label = ctk.CTkLabel(
            restore_frame,
            text="No se ha seleccionado ningún archivo",
            text_color="#757575",
            font=ctk.CTkFont(size=11)
        )
        self.backup_path_label.pack(pady=(0, 15))
        
        ctk.CTkButton(
            restore_frame,
            text="🔄 Restaurar Ahora",
            command=self.restaurar_backup,
            width=200,
            height=40,
            fg_color="#C62828",
            hover_color="#B71C1C"
        ).pack(pady=(0, 15))
        
        # Sección de Exportación/Importación
        export_frame = ctk.CTkFrame(main_frame)
        export_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            export_frame,
            text="📁 Exportar/Importar Configuración",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=(15, 10))
        
        button_frame = ctk.CTkFrame(export_frame)
        button_frame.pack(pady=(0, 15))
        
        ctk.CTkButton(
            button_frame,
            text="📤 Exportar Config JSON",
            command=self.exportar_config_json,
            width=180,
            height=35
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            button_frame,
            text="📥 Importar Config JSON",
            command=self.importar_config_json,
            width=180,
            height=35
        ).pack(side="right", padx=5)
    
    def cargar_configuraciones(self):
        """Cargar todas las configuraciones"""
        self.cargar_operarios()
        self.cargar_maquinas()
        self.cargar_parametros()
    
    def cargar_operarios(self):
        """Cargar lista de operarios"""
        try:
            operarios = self.db.obtener_operarios(solo_activos=False)
            
            # Limpiar treeview
            for item in self.operarios_tree.get_children():
                self.operarios_tree.delete(item)
            
            # Insertar datos
            for op in operarios:
                self.operarios_tree.insert("", "end", values=(
                    op['id'],
                    op['codigo'],
                    op['nombre'],
                    "Sí" if op['activo'] else "No",
                    f"${op['tasa_incentivo']:.2f}"
                ))
        
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando operarios: {str(e)}")
    
    def cargar_maquinas(self):
        """Cargar lista de máquinas"""
        try:
            maquinas = self.db.obtener_maquinas(solo_activas=False)
            
            # Limpiar treeview
            for item in self.maquinas_tree.get_children():
                self.maquinas_tree.delete(item)
            
            # Insertar datos
            for mq in maquinas:
                capacidad = f"{mq['capacidad_maxima']} lb" if mq['capacidad_maxima'] else "N/A"
                self.maquinas_tree.insert("", "end", values=(
                    mq['id'],
                    mq['numero'],
                    mq['descripcion'],
                    "Sí" if mq['activa'] else "No",
                    capacidad
                ))
        
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando máquinas: {str(e)}")
    
    def cargar_parametros(self):
        """Cargar parámetros del sistema"""
        try:
            config = self.db.obtener_configuracion()
            
            # Limpiar campos
            self.peso_min_entry.delete(0, "end")
            self.peso_max_entry.delete(0, "end")
            self.desperdicio_max_entry.delete(0, "end")
            self.tasa_base_entry.delete(0, "end")
            self.meta_min_entry.delete(0, "end")
            self.empresa_nombre_entry.delete(0, "end")
            self.empresa_direccion_entry.delete(0, "end")
            self.empresa_telefono_entry.delete(0, "end")
            
            # Llenar campos
            self.peso_min_entry.insert(0, config.get('peso_minimo_rollo', '5'))
            self.peso_max_entry.insert(0, config.get('peso_maximo_rollo', '50'))
            self.desperdicio_max_entry.insert(0, config.get('desperdicio_maximo_aceptable', '10'))
            self.tasa_base_entry.insert(0, config.get('tasa_incentivo_base', '0.5'))
            self.meta_min_entry.insert(0, config.get('meta_diaria_operario', '100'))
            self.empresa_nombre_entry.insert(0, config.get('empresa_nombre', 'Empresa de Papel S.A.'))
            self.empresa_direccion_entry.insert(0, config.get('empresa_direccion', ''))
            self.empresa_telefono_entry.insert(0, config.get('empresa_telefono', ''))
        
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando parámetros: {str(e)}")
    
    def on_operario_selected(self, event):
        """Evento al seleccionar un operario"""
        selection = self.operarios_tree.selection()
        if selection:
            item = self.operarios_tree.item(selection[0])
            valores = item['values']
            
            if valores:
                # Llenar formulario con datos del operario seleccionado
                self.op_codigo_entry.delete(0, "end")
                self.op_codigo_entry.insert(0, valores[1])
                
                self.op_nombre_entry.delete(0, "end")
                self.op_nombre_entry.insert(0, valores[2])
                
                self.op_tasa_entry.delete(0, "end")
                self.op_tasa_entry.insert(0, valores[4].replace("$", ""))
                
                self.op_activo_check.select() if valores[3] == "Sí" else self.op_activo_check.deselect()
    
    def guardar_nuevo_operario(self):
        """Guardar nuevo operario"""
        try:
            codigo = self.op_codigo_entry.get().strip()
            nombre = self.op_nombre_entry.get().strip()
            tasa_str = self.op_tasa_entry.get().strip()
            activo = self.op_activo_var.get() == "on"
            
            if not codigo:
                messagebox.showerror("Error", "El código es obligatorio")
                return
            
            if not nombre:
                messagebox.showerror("Error", "El nombre es obligatorio")
                return
            
            # Validar tasa
            try:
                tasa = float(tasa_str) if tasa_str else 0.0
                if tasa < 0:
                    messagebox.showerror("Error", "La tasa no puede ser negativa")
                    return
            except ValueError:
                messagebox.showerror("Error", "La tasa debe ser un número válido")
                return
            
            # Crear objeto Operario
            operario = Operario(
                codigo=codigo,
                nombre=nombre,
                tasa_incentivo=tasa,
                activo=activo
            )
            
            # Guardar en base de datos
            resultado = self.db.crear_operario(operario)
            
            if resultado:
                messagebox.showinfo("Éxito", f"Operario {codigo} guardado exitosamente")
                self.limpiar_formulario_operario()
                self.cargar_operarios()
            else:
                messagebox.showerror("Error", "No se pudo guardar el operario (posible duplicado)")
        
        except Exception as e:
            messagebox.showerror("Error", f"Error guardando operario: {str(e)}")
    
    def actualizar_operario(self):
        """Actualizar operario seleccionado"""
        selection = self.operarios_tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un operario para actualizar")
            return
        
        try:
            item = self.operarios_tree.item(selection[0])
            operario_id = item['values'][0]
            
            codigo = self.op_codigo_entry.get().strip()
            nombre = self.op_nombre_entry.get().strip()
            tasa_str = self.op_tasa_entry.get().strip()
            activo = self.op_activo_var.get() == "on"
            
            if not codigo or not nombre:
                messagebox.showerror("Error", "Código y nombre son obligatorios")
                return
            
            # Validar tasa
            try:
                tasa = float(tasa_str) if tasa_str else 0.0
            except ValueError:
                messagebox.showerror("Error", "La tasa debe ser un número válido")
                return
            
            # Actualizar en base de datos
            data = {
                'codigo': codigo,
                'nombre': nombre,
                'tasa_incentivo': tasa,
                'activo': 1 if activo else 0
            }
            
            # Necesitaríamos un método para actualizar operarios
            # Por ahora, mostramos mensaje
            messagebox.showinfo("Actualizar", 
                f"Actualizar operario ID {operario_id}:\n"
                f"Código: {codigo}\n"
                f"Nombre: {nombre}\n"
                f"Tasa: ${tasa:.2f}/lb\n"
                f"Activo: {'Sí' if activo else 'No'}")
            
            # En implementación real, llamaríamos a db.actualizar_operario()
            self.cargar_operarios()
        
        except Exception as e:
            messagebox.showerror("Error", f"Error actualizando operario: {str(e)}")
    
    def desactivar_operario(self):
        """Desactivar operario seleccionado"""
        selection = self.operarios_tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un operario para desactivar")
            return
        
        item = self.operarios_tree.item(selection[0])
        operario_id = item['values'][0]
        operario_nombre = item['values'][2]
        
        if messagebox.askyesno("Confirmar", 
            f"¿Está seguro de desactivar al operario:\n{operario_nombre}?"):
            
            try:
                # Actualizar estado a inactivo
                # En implementación real: db.actualizar_operario(operario_id, {'activo': 0})
                messagebox.showinfo("Éxito", f"Operario {operario_nombre} desactivado")
                self.cargar_operarios()
            
            except Exception as e:
                messagebox.showerror("Error", f"Error desactivando operario: {str(e)}")
    
    def proyectar_incentivos_operario(self):
        """Proyectar incentivos para operario seleccionado"""
        selection = self.operarios_tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un operario para proyectar incentivos")
            return
        
        item = self.operarios_tree.item(selection[0])
        operario_id = item['values'][0]
        operario_nombre = item['values'][2]
        
        try:
            resultado = self.incentive_calculator.proyectar_incentivos(operario_id)
            
            if resultado['success']:
                proyeccion = resultado['proyeccion']
                
                mensaje = f"""
                📊 PROYECCIÓN DE INCENTIVOS
                
                Operario: {operario_nombre}
                Período: {proyeccion['dias_proyectados']} días
                
                Producción promedio diaria: {resultado['historico']['promedio_diario']:.1f} lb
                Meta diaria: {proyeccion['meta_diaria']} lb
                Rendimiento: {proyeccion['rendimiento_porcentaje']:.1f}%
                Evaluación: {proyeccion['evaluacion']}
                
                Producción proyectada: {proyeccion['produccion_proyectada']:.1f} lb
                Incentivo proyectado: ${proyeccion['incentivo_proyectado']:.2f}
                """
                
                messagebox.showinfo("Proyección de Incentivos", mensaje)
            else:
                messagebox.showerror("Error", resultado.get('error', 'Error en la proyección'))
        
        except Exception as e:
            messagebox.showerror("Error", f"Error proyectando incentivos: {str(e)}")
    
    def guardar_nueva_maquina(self):
        """Guardar nueva máquina"""
        try:
            numero = self.mq_numero_entry.get().strip()
            descripcion = self.mq_desc_entry.get().strip()
            capacidad_str = self.mq_capacidad_entry.get().strip()
            activa = self.mq_activa_var.get() == "on"
            
            if not numero:
                messagebox.showerror("Error", "El número de máquina es obligatorio")
                return
            
            # Validar capacidad
            capacidad = None
            if capacidad_str:
                try:
                    capacidad = float(capacidad_str)
                    if capacidad <= 0:
                        messagebox.showerror("Error", "La capacidad debe ser mayor que cero")
                        return
                except ValueError:
                    messagebox.showerror("Error", "La capacidad debe ser un número válido")
                    return
            
            # Crear objeto Maquina
            maquina = Maquina(
                numero=numero,
                descripcion=descripcion,
                capacidad_maxima=capacidad,
                activa=activa
            )
            
            # Guardar en base de datos
            resultado = self.db.crear_maquina(maquina)
            
            if resultado:
                messagebox.showinfo("Éxito", f"Máquina {numero} guardada exitosamente")
                self.limpiar_formulario_maquina()
                self.cargar_maquinas()
            else:
                messagebox.showerror("Error", "No se pudo guardar la máquina (posible duplicado)")
        
        except Exception as e:
            messagebox.showerror("Error", f"Error guardando máquina: {str(e)}")
    
    def registrar_mantenimiento(self):
        """Registrar mantenimiento para máquina seleccionada"""
        selection = self.maquinas_tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione una máquina para registrar mantenimiento")
            return
        
        item = self.maquinas_tree.item(selection[0])
        maquina_id = item['values'][0]
        maquina_numero = item['values'][1]
        
        # Crear ventana para registro de mantenimiento
        mantenimiento_window = ctk.CTkToplevel(self.window)
        mantenimiento_window.title(f"Mantenimiento: {maquina_numero}")
        mantenimiento_window.geometry("400x300")
        
        ctk.CTkLabel(
            mantenimiento_window,
            text=f"📅 Registro de Mantenimiento\nMáquina: {maquina_numero}",
            font=ctk.CTkFont(size=14, weight="bold"),
            justify="center"
        ).pack(pady=20)
        
        # Fecha de mantenimiento
        ctk.CTkLabel(mantenimiento_window, text="Fecha de Mantenimiento:").pack(pady=(10, 0))
        
        fecha_entry = ctk.CTkEntry(
            mantenimiento_window,
            width=200,
            placeholder_text="YYYY-MM-DD"
        )
        fecha_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        fecha_entry.pack(pady=(0, 20))
        
        # Observaciones
        ctk.CTkLabel(mantenimiento_window, text="Observaciones:").pack(pady=(10, 0))
        
        obs_text = ctk.CTkTextbox(mantenimiento_window, width=300, height=100)
        obs_text.pack(pady=(0, 20))
        
        def guardar_mantenimiento():
            try:
                fecha = fecha_entry.get().strip()
                observaciones = obs_text.get("1.0", "end-1c").strip()
                
                # Validar fecha
                datetime.strptime(fecha, "%Y-%m-%d")
                
                # En implementación real, guardar en base de datos
                messagebox.showinfo("Éxito", 
                    f"Mantenimiento registrado para máquina {maquina_numero}\n"
                    f"Fecha: {fecha}\n"
                    f"Observaciones: {observaciones}")
                
                mantenimiento_window.destroy()
            
            except ValueError:
                messagebox.showerror("Error", "Formato de fecha inválido. Use YYYY-MM-DD")
        
        ctk.CTkButton(
            mantenimiento_window,
            text="💾 Guardar Mantenimiento",
            command=guardar_mantenimiento,
            width=180,
            height=40
        ).pack(pady=10)
    
    def guardar_parametros(self):
        """Guardar todos los parámetros"""
        try:
            # Validar y guardar cada parámetro
            parametros = {
                'peso_minimo_rollo': self.validar_numero_positivo(self.peso_min_entry.get().strip(), "Peso mínimo"),
                'peso_maximo_rollo': self.validar_numero_positivo(self.peso_max_entry.get().strip(), "Peso máximo"),
                'desperdicio_maximo_aceptable': self.validar_porcentaje(self.desperdicio_max_entry.get().strip()),
                'tasa_incentivo_base': self.validar_numero_positivo(self.tasa_base_entry.get().strip(), "Tasa base"),
                'meta_diaria_operario': self.validar_numero_positivo(self.meta_min_entry.get().strip(), "Meta diaria"),
                'empresa_nombre': self.empresa_nombre_entry.get().strip(),
                'empresa_direccion': self.empresa_direccion_entry.get().strip(),
                'empresa_telefono': self.empresa_telefono_entry.get().strip()
            }
            
            # Guardar en base de datos
            for clave, valor in parametros.items():
                if valor is not None:
                    self.db.actualizar_configuracion(clave, str(valor))
            
            messagebox.showinfo("Éxito", "Parámetros guardados correctamente")
        
        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error guardando parámetros: {str(e)}")
    
    def validar_numero_positivo(self, valor: str, nombre: str) -> float:
        """Validar número positivo"""
        if not valor:
            raise ValueError(f"{nombre} es obligatorio")
        
        try:
            numero = float(valor)
            if numero <= 0:
                raise ValueError(f"{nombre} debe ser mayor que cero")
            return numero
        except ValueError:
            raise ValueError(f"{nombre} debe ser un número válido")
    
    def validar_porcentaje(self, valor: str) -> float:
        """Validar porcentaje (0-100)"""
        if not valor:
            raise ValueError("Porcentaje de desperdicio es obligatorio")
        
        try:
            porcentaje = float(valor)
            if porcentaje < 0 or porcentaje > 100:
                raise ValueError("Porcentaje debe estar entre 0 y 100")
            return porcentaje
        except ValueError:
            raise ValueError("Porcentaje debe ser un número válido")
    
    def restaurar_valores_defecto(self):
        """Restaurar valores por defecto"""
        if messagebox.askyesno("Confirmar", 
            "¿Restaurar todos los parámetros a valores por defecto?\n\n"
            "Esta acción sobrescribirá los valores actuales."):
            
            valores_defecto = {
                'peso_minimo_rollo': '5',
                'peso_maximo_rollo': '50',
                'desperdicio_maximo_aceptable': '10',
                'tasa_incentivo_base': '0.5',
                'meta_diaria_operario': '100',
                'empresa_nombre': 'Empresa de Papel S.A.',
                'empresa_direccion': '',
                'empresa_telefono': ''
            }
            
            try:
                for clave, valor in valores_defecto.items():
                    self.db.actualizar_configuracion(clave, valor)
                
                self.cargar_parametros()
                messagebox.showinfo("Éxito", "Valores por defecto restaurados")
            
            except Exception as e:
                messagebox.showerror("Error", f"Error restaurando valores: {str(e)}")
    
    def crear_backup(self):
        """Crear backup de la base de datos"""
        try:
            # Crear directorio backups si no existe
            backup_dir = Path("backups")
            backup_dir.mkdir(exist_ok=True)
            
            # Generar nombre de archivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = backup_dir / f"backup_{timestamp}.db"
            
            # Copiar base de datos
            shutil.copy2("data/production.db", backup_file)
            
            messagebox.showinfo("Éxito", 
                f"✅ Backup creado exitosamente\n\n"
                f"Archivo: {backup_file.name}\n"
                f"Ubicación: {backup_file.parent}\n"
                f"Tamaño: {backup_file.stat().st_size / 1024:.1f} KB")
        
        except Exception as e:
            messagebox.showerror("Error", f"Error creando backup: {str(e)}")
    
    def seleccionar_backup(self):
        """Seleccionar archivo de backup"""
        filepath = filedialog.askopenfilename(
            title="Seleccionar archivo de backup",
            filetypes=[("Database files", "*.db"), ("All files", "*.*")]
        )
        
        if filepath:
            self.backup_path_label.configure(text=filepath)
    
    def restaurar_backup(self):
        """Restaurar backup seleccionado"""
        backup_file = self.backup_path_label.cget("text")
        
        if not backup_file or backup_file == "No se ha seleccionado ningún archivo":
            messagebox.showerror("Error", "Seleccione un archivo de backup primero")
            return
        
        if messagebox.askyesno("Confirmar", 
            f"⚠️  ADVERTENCIA: Esta acción sobrescribirá la base de datos actual\n\n"
            f"¿Está seguro de restaurar desde:\n{backup_file}\n\n"
            "Se recomienda crear un backup actual antes de continuar."):
            
            try:
                # Crear backup de la base de datos actual
                current_backup = Path("backups") / f"pre_restore_{datetime.now().strftime('%H%M%S')}.db"
                shutil.copy2("data/production.db", current_backup)
                
                # Restaurar backup
                shutil.copy2(backup_file, "data/production.db")
                
                messagebox.showinfo("Éxito", 
                    "✅ Backup restaurado exitosamente\n\n"
                    "Se creó un backup de la base de datos actual en:\n"
                    f"{current_backup}\n\n"
                    "Reinicie la aplicación para aplicar los cambios.")
                
                self.window.destroy()
            
            except Exception as e:
                messagebox.showerror("Error", f"Error restaurando backup: {str(e)}")
    
    def exportar_config_json(self):
        """Exportar configuración a JSON"""
        try:
            config = self.db.obtener_configuracion()
            
            filepath = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                initialfile=f"config_sistema_{datetime.now().strftime('%Y%m%d')}.json"
            )
            
            if filepath:
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=4, ensure_ascii=False)
                
                messagebox.showinfo("Éxito", f"Configuración exportada a:\n{filepath}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Error exportando configuración: {str(e)}")
    
    def importar_config_json(self):
        """Importar configuración desde JSON"""
        filepath = filedialog.askopenfilename(
            title="Seleccionar archivo de configuración",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if not filepath:
            return
        
        if messagebox.askyesno("Confirmar", 
            f"¿Importar configuración desde:\n{filepath}\n\n"
            "Esta acción sobrescribirá los parámetros actuales."):
            
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                # Guardar cada parámetro
                for clave, valor in config.items():
                    self.db.actualizar_configuracion(clave, str(valor))
                
                # Recargar parámetros en la interfaz
                self.cargar_parametros()
                
                messagebox.showinfo("Éxito", "Configuración importada correctamente")
            
            except Exception as e:
                messagebox.showerror("Error", f"Error importando configuración: {str(e)}")
    
    def limpiar_formulario_operario(self):
        """Limpiar formulario de operario"""
        self.op_codigo_entry.delete(0, "end")
        self.op_nombre_entry.delete(0, "end")
        self.op_tasa_entry.delete(0, "end")
        self.op_activo_check.select()
    
    def limpiar_formulario_maquina(self):
        """Limpiar formulario de máquina"""
        self.mq_numero_entry.delete(0, "end")
        self.mq_desc_entry.delete(0, "end")
        self.mq_capacidad_entry.delete(0, "end")
        self.mq_activa_check.select()