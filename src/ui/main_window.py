"""
Ventana principal del sistema
"""
import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
from typing import Optional

class MainWindow:
    def __init__(self, root, db, config):
        """Inicializar ventana principal"""
        self.root = root
        self.db = db
        self.config = config
        
        self.setup_ui()
        self.load_initial_data()
        
    def setup_ui(self):
        """Configurar la interfaz de usuario"""
        # Configurar grid
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
        
        # Crear barra lateral
        self.create_sidebar()
        
        # Crear área principal
        self.create_main_area()
        
    def create_sidebar(self):
        """Crear barra lateral con menú"""
        sidebar = ctk.CTkFrame(self.root, width=200, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_rowconfigure(8, weight=1)
        
        # Logo o título
        title_label = ctk.CTkLabel(
            sidebar, 
            text="CONTROL\nPRODUCCIÓN",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.grid(row=0, column=0, padx=20, pady=(20, 40))
        
        # Botones del menú
        buttons_info = [
            ("📥 Recepción MP", self.open_recepcion),
            ("⚙️ Producción", self.open_production),
            ("📊 Reportes", self.open_reports),
            ("⚙️ Configuración", self.open_config),
            ("🧮 Calcular Desperdicio", self.calculate_waste),
            ("💰 Incentivos", self.open_incentives),
            ("📦 Inventario", self.open_inventory),
            ("📈 Dashboard", self.open_dashboard)
        ]
        
        for i, (text, command) in enumerate(buttons_info, start=1):
            btn = ctk.CTkButton(
                sidebar,
                text=text,
                command=command,
                height=40,
                anchor="w",
                font=ctk.CTkFont(size=14)
            )
            btn.grid(row=i, column=0, padx=20, pady=5, sticky="ew")
            
        # Botón de salir
        exit_btn = ctk.CTkButton(
            sidebar,
            text="🚪 Salir",
            command=self.root.quit,
            fg_color="transparent",
            border_width=2,
            text_color=("gray10", "#DCE4EE"),
            height=40
        )
        exit_btn.grid(row=9, column=0, padx=20, pady=20, sticky="s")
        
    def create_main_area(self):
        """Crear área principal con pestañas"""
        # Frame principal
        self.main_frame = ctk.CTkFrame(self.root, corner_radius=0)
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)
        
        # Título
        self.title_label = ctk.CTkLabel(
            self.main_frame,
            text="Dashboard Principal",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.title_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Crear pestañas
        self.tabview = ctk.CTkTabview(self.main_frame)
        self.tabview.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
        # Añadir pestañas
        self.tabview.add("Resumen")
        self.tabview.add("Producción Hoy")
        self.tabview.add("Desperdicios")
        self.tabview.add("Alertas")
        
        # Configurar cada pestaña
        self.setup_summary_tab()
        self.setup_production_tab()
        self.setup_waste_tab()
        self.setup_alerts_tab()
        
    def setup_summary_tab(self):
        """Configurar pestaña de resumen"""
        tab = self.tabview.tab("Resumen")
        
        # Crear frames para métricas
        metrics_frame = ctk.CTkFrame(tab)
        metrics_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Métricas en grid 2x2
        for i in range(2):
            metrics_frame.grid_columnconfigure(i, weight=1)
            metrics_frame.grid_rowconfigure(i, weight=1)
            
        # Métricas (se actualizarán con datos reales)
        self.metrics = {}
        metric_configs = [
            ("Materia Prima Disponible", "1000 lb", 0, 0),
            ("Producción Hoy", "250 lb", 0, 1),
            ("Desperdicio %", "5.2%", 1, 0),
            ("Operarios Activos", "8", 1, 1)
        ]
        
        for title, value, row, col in metric_configs:
            frame = ctk.CTkFrame(metrics_frame)
            frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            
            title_label = ctk.CTkLabel(
                frame, 
                text=title,
                font=ctk.CTkFont(size=14)
            )
            title_label.pack(pady=(10, 5))
            
            value_label = ctk.CTkLabel(
                frame,
                text=value,
                font=ctk.CTkFont(size=28, weight="bold")
            )
            value_label.pack(pady=(0, 10))
            
            self.metrics[title] = value_label
    
    def setup_production_tab(self):
        """Configurar pestaña de producción del día"""
        tab = self.tabview.tab("Producción Hoy")
        
        # Frame con scroll
        scroll_frame = ctk.CTkScrollableFrame(tab)
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            scroll_frame,
            text="📊 Producción del Día",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(0, 20))
        
        # Aquí iría la tabla de producción
        ctk.CTkLabel(
            scroll_frame,
            text="Producción por operario (ejemplo):",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", pady=(0, 10))
        
        # Datos de ejemplo
        operarios = [
            ("OP-001", "Juan Pérez", "125.5 lb", "25 rollos"),
            ("OP-002", "María García", "98.3 lb", "20 rollos"),
            ("OP-003", "Carlos López", "145.2 lb", "28 rollos")
        ]
        
        for i, (codigo, nombre, peso, rollos) in enumerate(operarios):
            frame = ctk.CTkFrame(scroll_frame)
            frame.pack(fill="x", pady=5)
            
            ctk.CTkLabel(frame, text=f"{codigo} - {nombre}", width=150).pack(side="left", padx=5)
            ctk.CTkLabel(frame, text=peso, width=100).pack(side="left", padx=5)
            ctk.CTkLabel(frame, text=rollos, width=100).pack(side="left", padx=5)
    
    def setup_waste_tab(self):
        """Configurar pestaña de desperdicios"""
        tab = self.tabview.tab("Desperdicios")
        
        main_frame = ctk.CTkFrame(tab)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            main_frame,
            text="📈 Análisis de Desperdicios",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(0, 20))
        
        # Fórmula de cálculo
        formula_frame = ctk.CTkFrame(main_frame, fg_color="#E8F5E9")
        formula_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            formula_frame,
            text="Fórmula de cálculo:",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#2E7D32"
        ).pack(pady=(10, 5))
        
        ctk.CTkLabel(
            formula_frame,
            text="Desperdicio = Peso inicial papel - Σ(Peso rollos producidos)",
            font=ctk.CTkFont(size=12),
            text_color="#1B5E20"
        ).pack(pady=(0, 10))
        
        # Métricas de ejemplo
        metrics_frame = ctk.CTkFrame(main_frame)
        metrics_frame.pack(fill="x", pady=20)
        
        metrics = [
            ("Peso inicial papel", "1000 lb"),
            ("Total producido", "850 lb"),
            ("Desperdicio", "150 lb"),
            ("Porcentaje", "15%")
        ]
        
        for i, (nombre, valor) in enumerate(metrics):
            frame = ctk.CTkFrame(metrics_frame)
            frame.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="nsew")
            
            ctk.CTkLabel(
                frame,
                text=nombre,
                font=ctk.CTkFont(size=12)
            ).pack(pady=(10, 5))
            
            ctk.CTkLabel(
                frame,
                text=valor,
                font=ctk.CTkFont(size=16, weight="bold")
            ).pack(pady=(0, 10))
            
            metrics_frame.grid_columnconfigure(i%2, weight=1)
    
    def setup_alerts_tab(self):
        """Configurar pestaña de alertas"""
        tab = self.tabview.tab("Alertas")
        
        scroll_frame = ctk.CTkScrollableFrame(tab)
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            scroll_frame,
            text="⚠️ Alertas del Sistema",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(0, 20))
        
        # Alertas de ejemplo
        alertas = [
            ("Bajo", "Stock materia prima bajo", "Papel marrón < 200 lb"),
            ("Alto", "Desperdicio elevado", "Lote MP-2024-001: 18%"),
            ("Info", "Mantenimiento próximo", "Máquina MQ-003 en 2 días")
        ]
        
        colores = {"Bajo": "#FF9800", "Alto": "#F44336", "Info": "#2196F3"}
        
        for nivel, titulo, descripcion in alertas:
            frame = ctk.CTkFrame(scroll_frame, border_width=2)
            frame.pack(fill="x", pady=5)
            
            # Indicador de nivel
            indicator = ctk.CTkFrame(frame, width=10, fg_color=colores.get(nivel, "#757575"))
            indicator.pack(side="left", fill="y", padx=(5, 10))
            
            # Contenido
            content_frame = ctk.CTkFrame(frame, fg_color="transparent")
            content_frame.pack(side="left", fill="both", expand=True, pady=5)
            
            ctk.CTkLabel(
                content_frame,
                text=titulo,
                font=ctk.CTkFont(size=14, weight="bold")
            ).pack(anchor="w")
            
            ctk.CTkLabel(
                content_frame,
                text=descripcion,
                font=ctk.CTkFont(size=12)
            ).pack(anchor="w")
    
    # --- MÉTODOS PARA LOS BOTONES DEL MENÚ ---
    
    def open_recepcion(self):
        """Abrir ventana de recepción de materia prima"""
        try:
            from src.ui.recepcion_window import RecepcionWindow
            self.recepcion_window = RecepcionWindow(self.root, self.db)
        except Exception as e:
            import tkinter.messagebox as messagebox
            messagebox.showerror("Error", f"No se pudo abrir recepción: {e}")
    
    def open_production(self):
        """Abrir ventana de producción"""
        try:
            from src.ui.production_window import ProductionWindow
            self.production_window = ProductionWindow(self.root, self.db)
        except Exception as e:
            import tkinter.messagebox as messagebox
            messagebox.showerror("Error", f"No se pudo abrir producción: {e}")
    
    def open_reports(self):
        """Abrir ventana de reportes"""
        try:
            from src.ui.reports_window import ReportsWindow
            self.reports_window = ReportsWindow(self.root, self.db)
        except Exception as e:
            import tkinter.messagebox as messagebox
            messagebox.showerror("Error", f"No se pudo abrir reportes: {e}")
    
    def open_config(self):
        """Abrir ventana de configuración"""
        try:
            from src.ui.config_window import ConfigWindow
            self.config_window = ConfigWindow(self.root, self.db)
        except Exception as e:
            import tkinter.messagebox as messagebox
            messagebox.showerror("Error", f"No se pudo abrir configuración: {e}")
    
    def calculate_waste(self):
        """Calcular desperdicio"""
        import tkinter.messagebox as messagebox
        messagebox.showinfo("Calcular Desperdicio", 
                           "Esta función calculará el desperdicio basado en:\n"
                           "• Peso inicial del papel\n"
                           "• Sumatoria de rollos producidos\n"
                           "• Por todos los operarios")
    
    def open_incentives(self):
        """Abrir ventana de incentivos"""
        import tkinter.messagebox as messagebox
        messagebox.showinfo("Incentivos", 
                           "Sistema de cálculo de incentivos por producción\n"
                           "Funcionalidad en desarrollo")
    
    def open_inventory(self):
        """Abrir ventana de inventario"""
        import tkinter.messagebox as messagebox
        messagebox.showinfo("Inventario", 
                           "Control de inventario de:\n"
                           "• Materia prima\n"
                           "• Producto terminado\n"
                           "• Rollos de hilo")
    
    def open_dashboard(self):
        """Abrir dashboard"""
        # Mostrar el dashboard principal (ya estamos en él)
        self.tabview.set("Resumen")
        import tkinter.messagebox as messagebox
        messagebox.showinfo("Dashboard", 
                           "Dashboard principal con métricas clave\n"
                           "• Producción del día\n"
                           "• Desperdicios\n"
                           "• Eficiencia")
    
    def load_initial_data(self):
        """Cargar datos iniciales para el dashboard"""
        # Por ahora, datos de ejemplo
        # Más adelante se cargarán de la base de datos
        print("Cargando datos iniciales...")
        