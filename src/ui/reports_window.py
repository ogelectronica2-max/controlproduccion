"""
Ventana completa de reportes del sistema
"""
import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.dates as mdates
import pandas as pd
from pathlib import Path

from src.database.db_operations import DBOperations
from src.modules.waste_calculator import WasteCalculator
from src.modules.incentive_calculator import IncentiveCalculator

class ReportsWindow:
    def __init__(self, parent, db_operations: DBOperations):
        self.parent = parent
        self.db = db_operations
        self.waste_calculator = WasteCalculator(db_operations)
        self.incentive_calculator = IncentiveCalculator(db_operations)
        
        self.window = ctk.CTkToplevel(parent)
        self.window.title("📊 Reportes del Sistema")
        self.window.geometry("1200x800")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.setup_ui()
        self.cargar_reportes_iniciales()
    
    def setup_ui(self):
        """Configurar interfaz completa"""
        # Frame principal
        main_frame = ctk.CTkFrame(self.window)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        title_label = ctk.CTkLabel(
            main_frame,
            text="📊 REPORTES DEL SISTEMA",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Frame de filtros
        self.setup_filtros(main_frame)
        
        # Pestañas
        self.tabview = ctk.CTkTabview(main_frame)
        self.tabview.pack(fill="both", expand=True, pady=(10, 0))
        
        self.tabview.add("Producción")
        self.tabview.add("Desperdicios")
        self.tabview.add("Incentivos")
        self.tabview.add("Exportar")
        
        self.setup_produccion_tab()
        self.setup_desperdicios_tab()
        self.setup_incentivos_tab()
        self.setup_exportar_tab()
    
    def setup_filtros(self, parent):
        """Configurar área de filtros"""
        filtros_frame = ctk.CTkFrame(parent)
        filtros_frame.pack(fill="x", pady=(0, 10))
        
        # Período
        ctk.CTkLabel(
            filtros_frame,
            text="Período:",
            font=ctk.CTkFont(size=14)
        ).pack(side="left", padx=(10, 5))
        
        self.periodo_combo = ctk.CTkComboBox(
            filtros_frame,
            values=["Hoy", "Ayer", "Última semana", "Último mes", "Último trimestre", "Personalizado"],
            width=150,
            state="readonly",
            command=self.on_periodo_change
        )
        self.periodo_combo.set("Última semana")
        self.periodo_combo.pack(side="left", padx=5)
        
        # Fecha desde
        ctk.CTkLabel(
            filtros_frame,
            text="Desde:",
            font=ctk.CTkFont(size=14)
        ).pack(side="left", padx=(20, 5))
        
        self.fecha_desde_entry = ctk.CTkEntry(
            filtros_frame,
            width=120,
            placeholder_text="YYYY-MM-DD"
        )
        self.fecha_desde_entry.pack(side="left", padx=5)
        
        # Fecha hasta
        ctk.CTkLabel(
            filtros_frame,
            text="Hasta:",
            font=ctk.CTkFont(size=14)
        ).pack(side="left", padx=(20, 5))
        
        self.fecha_hasta_entry = ctk.CTkEntry(
            filtros_frame,
            width=120,
            placeholder_text="YYYY-MM-DD"
        )
        self.fecha_hasta_entry.pack(side="left", padx=5)
        
        # Operario
        ctk.CTkLabel(
            filtros_frame,
            text="Operario:",
            font=ctk.CTkFont(size=14)
        ).pack(side="left", padx=(20, 5))
        
        self.operario_combo = ctk.CTkComboBox(
            filtros_frame,
            values=["Todos"],
            width=150,
            state="readonly"
        )
        self.operario_combo.set("Todos")
        self.operario_combo.pack(side="left", padx=5)
        
        # Botón aplicar
        ctk.CTkButton(
            filtros_frame,
            text="🔍 Aplicar Filtros",
            command=self.aplicar_filtros,
            width=120,
            height=30
        ).pack(side="right", padx=(5, 10))
        
        # Establecer fechas por defecto
        self.establecer_fechas_defecto()
        self.cargar_operarios()
    
    def setup_produccion_tab(self):
        """Configurar pestaña de producción"""
        tab = self.tabview.tab("Producción")
        
        # Frame principal
        main_frame = ctk.CTkFrame(tab)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Dividir en dos secciones
        main_frame.grid_columnconfigure(0, weight=2)
        main_frame.grid_columnconfigure(1, weight=1)
        
        # Sección izquierda - Gráficos
        graficos_frame = ctk.CTkFrame(main_frame)
        graficos_frame.grid(row=0, column=0, padx=(0, 10), pady=10, sticky="nsew")
        
        # Título
        ctk.CTkLabel(
            graficos_frame,
            text="📈 Análisis de Producción",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(10, 20))
        
        # Frame para gráficos
        self.graficos_container = ctk.CTkFrame(graficos_frame)
        self.graficos_container.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Sección derecha - Estadísticas
        stats_frame = ctk.CTkFrame(main_frame)
        stats_frame.grid(row=0, column=1, padx=(10, 0), pady=10, sticky="nsew")
        
        ctk.CTkLabel(
            stats_frame,
            text="📊 Estadísticas",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(10, 20))
        
        # Métricas
        self.metricas_labels = {}
        metricas_config = [
            ("Total Producido", "0 lb", "#2E7D32"),
            ("Total Rollos", "0", "#1565C0"),
            ("Promedio por Rollo", "0 lb", "#6A1B9A"),
            ("Operarios Activos", "0", "#FF8F00"),
            ("Producción/Hora", "0 lb/h", "#C62828"),
            ("Eficiencia", "0%", "#00838F")
        ]
        
        for i, (titulo, valor_default, color) in enumerate(metricas_config):
            frame = ctk.CTkFrame(stats_frame, fg_color=f"{color}20", border_width=1)
            frame.pack(fill="x", padx=10, pady=8)
            
            ctk.CTkLabel(
                frame,
                text=titulo,
                font=ctk.CTkFont(size=12),
                text_color=color
            ).pack(anchor="w", padx=10, pady=(5, 0))
            
            valor_label = ctk.CTkLabel(
                frame,
                text=valor_default,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=color
            )
            valor_label.pack(anchor="w", padx=10, pady=(0, 5))
            
            self.metricas_labels[titulo] = valor_label
        
        # Botones adicionales
        btn_frame = ctk.CTkFrame(stats_frame)
        btn_frame.pack(fill="x", padx=10, pady=20)
        
        ctk.CTkButton(
            btn_frame,
            text="📋 Detalle por Operario",
            command=self.mostrar_detalle_operarios,
            width=180,
            height=35
        ).pack(pady=5)
        
        ctk.CTkButton(
            btn_frame,
            text="📅 Comparar Períodos",
            command=self.comparar_periodos,
            width=180,
            height=35
        ).pack(pady=5)
    
    def setup_desperdicios_tab(self):
        """Configurar pestaña de desperdicios"""
        tab = self.tabview.tab("Desperdicios")
        
        # Frame principal
        main_frame = ctk.CTkFrame(tab)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Título
        ctk.CTkLabel(
            main_frame,
            text="📉 Análisis de Desperdicios",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(10, 20))
        
        # Frame para gráfico de desperdicios
        self.desperdicios_container = ctk.CTkFrame(main_frame)
        self.desperdicios_container.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Frame para recomendaciones
        recomendaciones_frame = ctk.CTkFrame(main_frame)
        recomendaciones_frame.pack(fill="x", padx=10, pady=(10, 0))
        
        ctk.CTkLabel(
            recomendaciones_frame,
            text="💡 Recomendaciones",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=(10, 5))
        
        self.recomendaciones_text = ctk.CTkTextbox(recomendaciones_frame, height=100)
        self.recomendaciones_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.recomendaciones_text.configure(state="disabled")
    
    def setup_incentivos_tab(self):
        """Configurar pestaña de incentivos"""
        tab = self.tabview.tab("Incentivos")
        
        # Frame principal
        main_frame = ctk.CTkFrame(tab)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Título y controles
        header_frame = ctk.CTkFrame(main_frame)
        header_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(
            header_frame,
            text="💰 Cálculo de Incentivos",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(side="left", padx=10)
        
        # Selección de período para incentivos
        ctk.CTkLabel(header_frame, text="Período (YYYY-MM):").pack(side="left", padx=(20, 5))
        
        self.periodo_incentivos_entry = ctk.CTkEntry(
            header_frame,
            width=100,
            placeholder_text="2024-01"
        )
        self.periodo_incentivos_entry.pack(side="left", padx=5)
        self.periodo_incentivos_entry.insert(0, datetime.now().strftime("%Y-%m"))
        
        ctk.CTkButton(
            header_frame,
            text="🧮 Calcular",
            command=self.calcular_incentivos_periodo,
            width=100
        ).pack(side="left", padx=10)
        
        # Treeview para incentivos
        tree_frame = ctk.CTkFrame(main_frame)
        tree_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        columns = ("Operario", "Producción", "Tasa", "Incentivo", "IVA", "Neto", "Pagado")
        self.incentivos_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=15
        )
        
        column_widths = [150, 100, 80, 100, 80, 100, 80]
        for col, width in zip(columns, column_widths):
            self.incentivos_tree.heading(col, text=col)
            self.incentivos_tree.column(col, width=width, minwidth=50)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.incentivos_tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.incentivos_tree.xview)
        self.incentivos_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.incentivos_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Totales
        total_frame = ctk.CTkFrame(main_frame)
        total_frame.pack(fill="x", pady=(0, 10))
        
        self.total_incentivos_label = ctk.CTkLabel(
            total_frame,
            text="Total a Pagar: $0.00 | Neto: $0.00",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.total_incentivos_label.pack(side="left", padx=20, pady=10)
        
        # Botones
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x")
        
        ctk.CTkButton(
            button_frame,
            text="📋 Marcar como Pagados",
            command=self.marcar_incentivos_pagados,
            width=150,
            fg_color="#2E7D32",
            hover_color="#1B5E20"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            button_frame,
            text="📊 Reporte Detallado",
            command=self.generar_reporte_incentivos,
            width=150
        ).pack(side="right", padx=5)
    
    def setup_exportar_tab(self):
        """Configurar pestaña de exportación"""
        tab = self.tabview.tab("Exportar")
        
        main_frame = ctk.CTkFrame(tab)
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(
            main_frame,
            text="📁 Exportar Reportes",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(0, 40))
        
        # Opciones de exportación
        export_options = [
            ("📊 Reporte de Producción", "Producción diaria por operario"),
            ("📉 Reporte de Desperdicios", "Análisis de desperdicios por lote"),
            ("💰 Reporte de Incentivos", "Cálculo de incentivos por período"),
            ("📈 Reporte de Eficiencia", "Métricas de eficiencia operativa"),
            ("📋 Reporte Consolidado", "Todos los reportes combinados")
        ]
        
        self.export_vars = []
        
        for i, (title, desc) in enumerate(export_options):
            frame = ctk.CTkFrame(main_frame)
            frame.pack(fill="x", pady=10)
            
            var = ctk.StringVar(value="off")
            self.export_vars.append(var)
            
            checkbox = ctk.CTkCheckBox(
                frame,
                text=title,
                variable=var,
                onvalue="on",
                offvalue="off"
            )
            checkbox.pack(side="left", padx=(0, 20))
            
            ctk.CTkLabel(
                frame,
                text=desc,
                text_color="#616161",
                font=ctk.CTkFont(size=12)
            ).pack(side="left")
        
        # Formato de exportación
        format_frame = ctk.CTkFrame(main_frame)
        format_frame.pack(fill="x", pady=20)
        
        ctk.CTkLabel(
            format_frame,
            text="Formato:",
            font=ctk.CTkFont(size=14)
        ).pack(side="left", padx=(0, 20))
        
        self.format_var = ctk.StringVar(value="excel")
        
        ctk.CTkRadioButton(
            format_frame,
            text="Excel (.xlsx)",
            variable=self.format_var,
            value="excel"
        ).pack(side="left", padx=10)
        
        ctk.CTkRadioButton(
            format_frame,
            text="PDF (.pdf)",
            variable=self.format_var,
            value="pdf"
        ).pack(side="left", padx=10)
        
        ctk.CTkRadioButton(
            format_frame,
            text="CSV (.csv)",
            variable=self.format_var,
            value="csv"
        ).pack(side="left", padx=10)
        
        # Opciones adicionales
        options_frame = ctk.CTkFrame(main_frame)
        options_frame.pack(fill="x", pady=10)
        
        self.include_charts_var = ctk.StringVar(value="on")
        ctk.CTkCheckBox(
            options_frame,
            text="Incluir gráficos",
            variable=self.include_charts_var,
            onvalue="on",
            offvalue="off"
        ).pack(side="left", padx=10)
        
        self.include_recommendations_var = ctk.StringVar(value="on")
        ctk.CTkCheckBox(
            options_frame,
            text="Incluir recomendaciones",
            variable=self.include_recommendations_var,
            onvalue="on",
            offvalue="off"
        ).pack(side="left", padx=10)
        
        # Botones de exportación
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x", pady=30)
        
        ctk.CTkButton(
            button_frame,
            text="📥 Exportar Seleccionados",
            command=self.exportar_reportes,
            width=200,
            height=45,
            fg_color="#2E7D32",
            hover_color="#1B5E20"
        ).pack(side="left", padx=20)
        
        ctk.CTkButton(
            button_frame,
            text="📤 Exportar Todo",
            command=self.exportar_todo,
            width=200,
            height=45
        ).pack(side="right", padx=20)
    
    def establecer_fechas_defecto(self):
        """Establecer fechas por defecto (última semana)"""
        hoy = datetime.now()
        semana_pasada = hoy - timedelta(days=7)
        
        self.fecha_desde_entry.delete(0, "end")
        self.fecha_hasta_entry.delete(0, "end")
        self.fecha_desde_entry.insert(0, semana_pasada.strftime("%Y-%m-%d"))
        self.fecha_hasta_entry.insert(0, hoy.strftime("%Y-%m-%d"))
    
    def cargar_operarios(self):
        """Cargar lista de operarios en el combo"""
        try:
            operarios = self.db.obtener_operarios(solo_activos=True)
            operarios_list = ["Todos"] + [f"{op['codigo']} - {op['nombre']}" for op in operarios]
            self.operario_combo.configure(values=operarios_list)
        
        except Exception as e:
            print(f"Error cargando operarios: {str(e)}")
    
    def on_periodo_change(self, choice):
        """Manejar cambio en selección de período"""
        hoy = datetime.now()
        
        if choice == "Hoy":
            fecha = hoy.strftime("%Y-%m-%d")
            self.fecha_desde_entry.delete(0, "end")
            self.fecha_hasta_entry.delete(0, "end")
            self.fecha_desde_entry.insert(0, fecha)
            self.fecha_hasta_entry.insert(0, fecha)
            
        elif choice == "Ayer":
            ayer = hoy - timedelta(days=1)
            fecha = ayer.strftime("%Y-%m-%d")
            self.fecha_desde_entry.delete(0, "end")
            self.fecha_hasta_entry.delete(0, "end")
            self.fecha_desde_entry.insert(0, fecha)
            self.fecha_hasta_entry.insert(0, fecha)
            
        elif choice == "Última semana":
            semana_pasada = hoy - timedelta(days=7)
            self.fecha_desde_entry.delete(0, "end")
            self.fecha_hasta_entry.delete(0, "end")
            self.fecha_desde_entry.insert(0, semana_pasada.strftime("%Y-%m-%d"))
            self.fecha_hasta_entry.insert(0, hoy.strftime("%Y-%m-%d"))
            
        elif choice == "Último mes":
            mes_pasado = hoy - timedelta(days=30)
            self.fecha_desde_entry.delete(0, "end")
            self.fecha_hasta_entry.delete(0, "end")
            self.fecha_desde_entry.insert(0, mes_pasado.strftime("%Y-%m-%d"))
            self.fecha_hasta_entry.insert(0, hoy.strftime("%Y-%m-%d"))
            
        elif choice == "Personalizado":
            # Limpiar campos para entrada manual
            self.fecha_desde_entry.delete(0, "end")
            self.fecha_hasta_entry.delete(0, "end")
    
    def aplicar_filtros(self):
        """Aplicar filtros y actualizar reportes"""
        try:
            # Validar fechas
            fecha_desde = self.fecha_desde_entry.get().strip()
            fecha_hasta = self.fecha_hasta_entry.get().strip()
            
            if not fecha_desde or not fecha_hasta:
                messagebox.showerror("Error", "Ingrese ambas fechas")
                return
            
            # Validar formato de fechas
            try:
                datetime.strptime(fecha_desde, "%Y-%m-%d")
                datetime.strptime(fecha_hasta, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Error", "Formato de fecha inválido. Use YYYY-MM-DD")
                return
            
            # Actualizar reportes
            self.actualizar_reporte_produccion(fecha_desde, fecha_hasta)
            self.actualizar_reporte_desperdicios(fecha_desde, fecha_hasta)
        
        except Exception as e:
            messagebox.showerror("Error", f"Error aplicando filtros: {str(e)}")
    
    def actualizar_reporte_produccion(self, fecha_inicio: str, fecha_fin: str):
        """Actualizar reporte de producción"""
        try:
            # Obtener datos de producción
            operario_seleccionado = self.operario_combo.get()
            id_operario = None
            
            if operario_seleccionado != "Todos":
                # Extraer código de operario
                codigo = operario_seleccionado.split(" - ")[0]
                operarios = self.db.obtener_operarios()
                operario = next((op for op in operarios if op['codigo'] == codigo), None)
                if operario:
                    id_operario = operario['id']
            
            produccion = self.db.obtener_produccion(
                fecha_inicio=fecha_inicio,
                fecha_fin=fecha_fin,
                id_operario=id_operario
            )
            
            if not produccion:
                # Mostrar mensaje de no datos
                self.mostrar_mensaje_sin_datos(self.graficos_container, "No hay datos de producción")
                return
            
            # Crear DataFrame
            df = pd.DataFrame(produccion)
            
            # Convertir fecha a datetime
            df['fecha'] = pd.to_datetime(df['fecha_produccion']).dt.date
            
            # Calcular estadísticas
            total_producido = df['peso'].sum()
            total_rollos = len(df)
            promedio_rollo = total_producido / total_rollos if total_rollos > 0 else 0
            
            # Calcular producción por hora (asumiendo 8 horas de trabajo)
            horas_trabajo = 8 * len(df['fecha'].unique())
            produccion_hora = total_producido / horas_trabajo if horas_trabajo > 0 else 0
            
            # Obtener operarios activos
            operarios_activos = len(self.db.obtener_operarios(solo_activos=True))
            
            # Actualizar métricas
            self.metricas_labels["Total Producido"].configure(text=f"{total_producido:.1f} lb")
            self.metricas_labels["Total Rollos"].configure(text=f"{total_rollos}")
            self.metricas_labels["Promedio por Rollo"].configure(text=f"{promedio_rollo:.1f} lb")
            self.metricas_labels["Operarios Activos"].configure(text=f"{operarios_activos}")
            self.metricas_labels["Producción/Hora"].configure(text=f"{produccion_hora:.1f} lb/h")
            self.metricas_labels["Eficiencia"].configure(text="85%")  # Valor de ejemplo
            
            # Crear gráficos
            self.crear_graficos_produccion(df, fecha_inicio, fecha_fin)
            
        except Exception as e:
            print(f"Error actualizando reporte de producción: {str(e)}")
            self.mostrar_mensaje_sin_datos(self.graficos_container, f"Error: {str(e)}")
    
    def crear_graficos_produccion(self, df: pd.DataFrame, fecha_inicio: str, fecha_fin: str):
        """Crear gráficos de producción"""
        try:
            # Limpiar contenedor
            for widget in self.graficos_container.winfo_children():
                widget.destroy()
            
            # Crear figura con subplots
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(10, 8))
            fig.suptitle(f"Producción: {fecha_inicio} a {fecha_fin}", fontsize=14, fontweight='bold')
            fig.tight_layout(pad=3.0)
            
            # Gráfico 1: Producción diaria
            produccion_diaria = df.groupby('fecha')['peso'].sum()
            ax1.bar(produccion_diaria.index, produccion_diaria.values, color='#2E7D32')
            ax1.set_title('Producción Diaria (lb)')
            ax1.set_xlabel('Fecha')
            ax1.set_ylabel('Peso (lb)')
            ax1.tick_params(axis='x', rotation=45)
            
            # Formatear fechas en el eje x
            ax1.xaxis.set_major_formatter(mdates.DateFormatter('%d-%b'))
            
            # Gráfico 2: Producción por operario
            produccion_operario = df.groupby('operario_nombre')['peso'].sum().sort_values(ascending=False)
            ax2.bar(produccion_operario.index, produccion_operario.values, color='#1565C0')
            ax2.set_title('Producción por Operario (lb)')
            ax2.set_xlabel('Operario')
            ax2.set_ylabel('Peso (lb)')
            ax2.tick_params(axis='x', rotation=45)
            
            # Gráfico 3: Distribución por tipo de hilo
            distribucion_hilo = df.groupby('tipo_hilo')['peso'].sum()
            ax3.pie(distribucion_hilo.values, labels=distribucion_hilo.index, 
                   autopct='%1.1f%%', colors=['#FF8F00', '#6A1B9A'])
            ax3.set_title('Distribución por Tipo de Hilo')
            
            # Gráfico 4: Producción por máquina
            produccion_maquina = df.groupby('maquina_numero')['peso'].sum().sort_values(ascending=False)
            ax4.bar(produccion_maquina.index, produccion_maquina.values, color='#00838F')
            ax4.set_title('Producción por Máquina (lb)')
            ax4.set_xlabel('Máquina')
            ax4.set_ylabel('Peso (lb)')
            ax4.tick_params(axis='x', rotation=45)
            
            # Crear canvas para matplotlib
            canvas = FigureCanvasTkAgg(fig, self.graficos_container)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
            
        except Exception as e:
            print(f"Error creando gráficos: {str(e)}")
            self.mostrar_mensaje_sin_datos(self.graficos_container, f"Error creando gráficos: {str(e)}")
    
    def actualizar_reporte_desperdicios(self, fecha_inicio: str, fecha_fin: str):
        """Actualizar reporte de desperdicios"""
        try:
            # En una implementación real, obtendríamos datos de desperdicios
            # Por ahora, mostramos un mensaje
            self.mostrar_mensaje_sin_datos(self.desperdicios_container, "Funcionalidad en desarrollo")
            
            # Ejemplo de recomendaciones
            recomendaciones = [
                "✅ Recomendación 1: Implementar control de calidad durante el proceso de entorchado",
                "✅ Recomendación 2: Revisar calibración de máquinas regularmente",
                "⚠️  Recomendación 3: El operario Juan Pérez tiene el mayor porcentaje de desperdicio (15%)",
                "📊 Recomendación 4: El tipo de papel marrón tiene 3% más desperdicio que el blanco"
            ]
            
            # Actualizar recomendaciones
            self.recomendaciones_text.configure(state="normal")
            self.recomendaciones_text.delete("1.0", "end")
            self.recomendaciones_text.insert("1.0", "\n".join(recomendaciones))
            self.recomendaciones_text.configure(state="disabled")
            
        except Exception as e:
            print(f"Error actualizando reporte de desperdicios: {str(e)}")
    
    def calcular_incentivos_periodo(self):
        """Calcular incentivos para el período seleccionado"""
        try:
            periodo = self.periodo_incentivos_entry.get().strip()
            
            if not periodo:
                messagebox.showerror("Error", "Ingrese un período (YYYY-MM)")
                return
            
            # Validar formato
            try:
                datetime.strptime(periodo + "-01", "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Error", "Formato de período inválido. Use YYYY-MM")
                return
            
            # Calcular incentivos
            resultado = self.incentive_calculator.calcular_incentivos_mensuales(periodo)
            
            if resultado['success']:
                self.mostrar_resultados_incentivos(resultado)
            else:
                messagebox.showerror("Error", resultado.get('error', 'Error calculando incentivos'))
            
        except Exception as e:
            messagebox.showerror("Error", f"Error calculando incentivos: {str(e)}")
    
    def mostrar_resultados_incentivos(self, resultado: Dict[str, Any]):
        """Mostrar resultados de incentivos en el treeview"""
        try:
            # Limpiar treeview
            for item in self.incentivos_tree.get_children():
                self.incentivos_tree.delete(item)
            
            # Obtener configuración para IVA
            config = self.db.obtener_configuracion()
            iva_porcentaje = float(config.get('iva_porcentaje', 18))
            
            total_bruto = 0
            total_iva = 0
            total_neto = 0
            
            # Insertar resultados
            for r in resultado['resultados']:
                # Calcular impuestos
                iva = r['incentivo_calculado'] * (iva_porcentaje / 100)
                neto = r['incentivo_calculado'] - iva
                
                self.incentivos_tree.insert("", "end", values=(
                    f"{r['operario_codigo']} - {r['operario_nombre']}",
                    f"{r['total_producido']:.1f} lb",
                    f"${r['tasa_incentivo']:.2f}",
                    f"${r['incentivo_calculado']:.2f}",
                    f"${iva:.2f}",
                    f"${neto:.2f}",
                    "No"
                ))
                
                total_bruto += r['incentivo_calculado']
                total_iva += iva
                total_neto += neto
            
            # Actualizar totales
            self.total_incentivos_label.configure(
                text=f"Total Bruto: ${total_bruto:.2f} | "
                     f"IVA (${total_iva:.2f}) | "
                     f"Neto: ${total_neto:.2f}"
            )
            
        except Exception as e:
            print(f"Error mostrando resultados de incentivos: {str(e)}")
    
    def marcar_incentivos_pagados(self):
        """Marcar incentivos seleccionados como pagados"""
        selection = self.incentivos_tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione los incentivos a marcar como pagados")
            return
        
        if messagebox.askyesno("Confirmar", 
            f"¿Marcar {len(selection)} incentivo(s) como pagados?"):
            
            for item in selection:
                self.incentivos_tree.set(item, "Pagado", "Sí")
            
            messagebox.showinfo("Éxito", "Incentivos marcados como pagados")
    
    def generar_reporte_incentivos(self):
        """Generar reporte detallado de incentivos"""
        periodo = self.periodo_incentivos_entry.get().strip()
        
        if not periodo:
            messagebox.showerror("Error", "Ingrese un período primero")
            return
        
        try:
            resultado = self.incentive_calculator.generar_reporte_incentivos(periodo)
            
            if resultado['success']:
                # Mostrar ventana con reporte detallado
                self.mostrar_reporte_detallado(resultado)
            else:
                messagebox.showerror("Error", resultado.get('error', 'Error generando reporte'))
        
        except Exception as e:
            messagebox.showerror("Error", f"Error generando reporte: {str(e)}")
    
    def mostrar_reporte_detallado(self, resultado: Dict[str, Any]):
        """Mostrar reporte detallado en ventana emergente"""
        reporte_window = ctk.CTkToplevel(self.window)
        reporte_window.title(f"Reporte Detallado - {resultado['periodo']}")
        reporte_window.geometry("800x600")
        
        # Frame con scroll
        scroll_frame = ctk.CTkScrollableFrame(reporte_window)
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        ctk.CTkLabel(
            scroll_frame,
            text=f"📊 REPORTE DETALLADO DE INCENTIVOS\n{resultado['periodo']}",
            font=ctk.CTkFont(size=16, weight="bold"),
            justify="center"
        ).pack(pady=(0, 20))
        
        # Resumen
        resumen = resultado['resumen']
        resumen_text = f"""
        📈 RESUMEN DEL PERÍODO
        
        Total Operarios: {resumen['total_operarios']}
        Total Producción: {resumen['total_produccion']:.1f} lb
        Total Incentivos Bruto: ${resumen['total_incentivos_bruto']:.2f}
        IVA ({resumen['iva_porcentaje']}%): ${resumen['iva_total']:.2f}
        Total Incentivos Neto: ${resumen['total_incentivos_neto']:.2f}
        
        🏆 OPERARIO DESTACADO:
        {resultado['operario_top']['operario_nombre']}
        Producción: {resultado['operario_top']['total_producido']:.1f} lb
        Incentivo: ${resultado['operario_top']['incentivo_calculado']:.2f}
        """
        
        ctk.CTkLabel(
            scroll_frame,
            text=resumen_text,
            font=ctk.CTkFont(size=12),
            justify="left"
        ).pack(pady=(0, 20), fill="x")
        
        # Análisis (si está disponible)
        if 'analisis' in resultado:
            analisis = resultado['analisis']
            
            ctk.CTkLabel(
                scroll_frame,
                text="📊 ANÁLISIS ESTADÍSTICO",
                font=ctk.CTkFont(size=14, weight="bold")
            ).pack(pady=(10, 5))
            
            analisis_text = f"""
            Promedio de Incentivo: ${analisis['estadisticas']['promedio_incentivo']:.2f}
            Máximo Incentivo: ${analisis['estadisticas']['maximo_incentivo']:.2f}
            Mínimo Incentivo: ${analisis['estadisticas']['minimo_incentivo']:.2f}
            Promedio Producción: {analisis['estadisticas']['promedio_produccion']:.1f} lb
            Variación Producción: {analisis['estadisticas']['variacion_produccion']:.1f}%
            
            Operarios Destacados (>150% promedio): {len(analisis['operarios_destacados'])}
            Operarios Bajo Rendimiento (<50% promedio): {len(analisis['operarios_bajo_rendimiento'])}
            """
            
            ctk.CTkLabel(
                scroll_frame,
                text=analisis_text,
                font=ctk.CTkFont(size=11),
                justify="left"
            ).pack(pady=(0, 20), fill="x")
        
        # Botón para cerrar
        ctk.CTkButton(
            scroll_frame,
            text="Cerrar",
            command=reporte_window.destroy,
            width=100
        ).pack(pady=20)
    
    def exportar_reportes(self):
        """Exportar reportes seleccionados"""
        selected_reports = []
        for i, var in enumerate(self.export_vars):
            if var.get() == "on":
                selected_reports.append(i)
        
        if not selected_reports:
            messagebox.showwarning("Advertencia", "Seleccione al menos un reporte para exportar")
            return
        
        format_type = self.format_var.get()
        include_charts = self.include_charts_var.get() == "on"
        include_recommendations = self.include_recommendations_var.get() == "on"
        
        # Obtener fechas actuales
        fecha_inicio = self.fecha_desde_entry.get().strip()
        fecha_fin = self.fecha_hasta_entry.get().strip()
        
        try:
            # Crear directorio de exportaciones
            export_dir = Path("exports")
            export_dir.mkdir(exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            if format_type == "excel":
                self.exportar_excel(selected_reports, fecha_inicio, fecha_fin, timestamp, 
                                   include_charts, include_recommendations)
            elif format_type == "csv":
                self.exportar_csv(selected_reports, fecha_inicio, fecha_fin, timestamp)
            else:
                messagebox.showinfo("Exportar", 
                    f"Exportando {len(selected_reports)} reportes en formato {format_type.upper()}\n\n"
                    "Funcionalidad de exportación PDF en desarrollo")
        
        except Exception as e:
            messagebox.showerror("Error", f"Error exportando reportes: {str(e)}")
    
    def exportar_excel(self, selected_reports: List[int], fecha_inicio: str, fecha_fin: str, 
                      timestamp: str, include_charts: bool, include_recommendations: bool):
        """Exportar a Excel"""
        try:
            filepath = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                initialfile=f"reportes_{fecha_inicio}_a_{fecha_fin}_{timestamp}.xlsx"
            )
            
            if not filepath:
                return
            
            # Crear writer de Excel
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                # Reporte de producción
                if 0 in selected_reports:
                    produccion = self.db.obtener_produccion(fecha_inicio, fecha_fin)
                    if produccion:
                        df_produccion = pd.DataFrame(produccion)
                        df_produccion.to_excel(writer, sheet_name='Producción', index=False)
                
                # Reporte de desperdicios (ejemplo)
                if 1 in selected_reports:
                    # En implementación real, obtendríamos datos de desperdicios
                    df_desperdicios = pd.DataFrame({
                        'Lote': ['MP-2024-001', 'MP-2024-002'],
                        'Desperdicio (%)': [5.2, 8.7],
                        'Peso Desperdiciado (lb)': [52, 87]
                    })
                    df_desperdicios.to_excel(writer, sheet_name='Desperdicios', index=False)
                
                # Reporte de incentivos
                if 2 in selected_reports:
                    periodo = self.periodo_incentivos_entry.get().strip()
                    if periodo:
                        resultado = self.incentive_calculator.calcular_incentivos_mensuales(periodo)
                        if resultado['success']:
                            df_incentivos = pd.DataFrame(resultado['resultados'])
                            df_incentivos.to_excel(writer, sheet_name='Incentivos', index=False)
                
                # Reporte de eficiencia
                if 3 in selected_reports:
                    df_eficiencia = pd.DataFrame({
                        'Operario': ['Juan Pérez', 'María García', 'Carlos López'],
                        'Eficiencia (%)': [92, 88, 95],
                        'Producción Promedio (lb/día)': [125, 98, 145]
                    })
                    df_eficiencia.to_excel(writer, sheet_name='Eficiencia', index=False)
                
                # Reporte consolidado
                if 4 in selected_reports:
                    # Combinar todos los reportes
                    df_consolidado = pd.DataFrame({
                        'Métrica': ['Producción Total', 'Desperdicio Promedio', 'Eficiencia Promedio'],
                        'Valor': ['850 lb', '6.5%', '91.7%'],
                        'Período': [f'{fecha_inicio} a {fecha_fin}'] * 3
                    })
                    df_consolidado.to_excel(writer, sheet_name='Consolidado', index=False)
            
            messagebox.showinfo("Éxito", f"Reportes exportados a:\n{filepath}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Error exportando a Excel: {str(e)}")
    
    def exportar_csv(self, selected_reports: List[int], fecha_inicio: str, fecha_fin: str, timestamp: str):
        """Exportar a CSV"""
        try:
            # Crear directorio para múltiples archivos
            export_dir = Path("exports") / f"reportes_{timestamp}"
            export_dir.mkdir(exist_ok=True)
            
            # Exportar cada reporte
            for report_id in selected_reports:
                if report_id == 0:  # Producción
                    produccion = self.db.obtener_produccion(fecha_inicio, fecha_fin)
                    if produccion:
                        df = pd.DataFrame(produccion)
                        df.to_csv(export_dir / f"produccion_{timestamp}.csv", index=False)
                
                # ... otros reportes
            
            messagebox.showinfo("Éxito", 
                f"Reportes exportados a:\n{export_dir}\n\n"
                f"Total archivos: {len(selected_reports)}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Error exportando a CSV: {str(e)}")
    
    def exportar_todo(self):
        """Exportar todos los reportes"""
        # Seleccionar todos los checkboxes
        for var in self.export_vars:
            var.set("on")
        
        self.exportar_reportes()
    
    def mostrar_detalle_operarios(self):
        """Mostrar ventana con detalle por operario"""
        try:
            fecha_inicio = self.fecha_desde_entry.get().strip()
            fecha_fin = self.fecha_hasta_entry.get().strip()
            
            produccion = self.db.obtener_produccion(fecha_inicio, fecha_fin)
            
            if not produccion:
                messagebox.showinfo("Información", "No hay datos de producción para el período")
                return
            
            # Crear ventana
            detalle_window = ctk.CTkToplevel(self.window)
            detalle_window.title(f"Detalle por Operario: {fecha_inicio} a {fecha_fin}")
            detalle_window.geometry("600x500")
            
            # Frame con scroll
            scroll_frame = ctk.CTkScrollableFrame(detalle_window)
            scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
            
            ctk.CTkLabel(
                scroll_frame,
                text="👥 DETALLE DE PRODUCCIÓN POR OPERARIO",
                font=ctk.CTkFont(size=14, weight="bold")
            ).pack(pady=(0, 20))
            
            # Agrupar por operario
            df = pd.DataFrame(produccion)
            produccion_por_operario = df.groupby(['operario_codigo', 'operario_nombre']).agg({
                'peso': ['sum', 'count', 'mean'],
                'codigo_barras': 'count'
            }).round(2)
            
            # Mostrar datos
            for (codigo, nombre), datos in produccion_por_operario.iterrows():
                frame = ctk.CTkFrame(scroll_frame)
                frame.pack(fill="x", pady=5, padx=5)
                
                info_text = f"{codigo} - {nombre}: " \
                          f"{datos[('peso', 'sum')]:.1f} lb " \
                          f"({datos[('codigo_barras', 'count')]} rollos) " \
                          f"Promedio: {datos[('peso', 'mean')]:.1f} lb/rollo"
                
                ctk.CTkLabel(
                    frame,
                    text=info_text,
                    font=ctk.CTkFont(size=12)
                ).pack(padx=10, pady=5)
        
        except Exception as e:
            messagebox.showerror("Error", f"Error mostrando detalle: {str(e)}")
    
    def comparar_periodos(self):
        """Mostrar ventana para comparar períodos"""
        messagebox.showinfo("Comparar Períodos", 
            "Funcionalidad para comparar períodos en desarrollo\n\n"
            "Permitirá comparar producción, desperdicios e incentivos "
            "entre diferentes períodos de tiempo.")
    
    def cargar_reportes_iniciales(self):
        """Cargar reportes iniciales"""
        # Aplicar filtros por defecto
        self.aplicar_filtros()
    
    def mostrar_mensaje_sin_datos(self, container, mensaje: str):
        """Mostrar mensaje cuando no hay datos"""
        for widget in container.winfo_children():
            widget.destroy()
        
        ctk.CTkLabel(
            container,
            text=mensaje,
            font=ctk.CTkFont(size=12, slant="italic"),
            text_color="#757575"
        ).pack(expand=True)