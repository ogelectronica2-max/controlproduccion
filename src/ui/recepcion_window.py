"""
Ventana de recepción de materia prima
Sistema de Control de Producción - Empresa de Papel
"""
import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from typing import Optional
import pandas as pd
from pathlib import Path

class RecepcionWindow:
    def __init__(self, parent, db_handler):
        """Inicializar ventana de recepción"""
        self.parent = parent
        self.db = db_handler
        
        # Crear ventana emergente
        self.window = ctk.CTkToplevel(parent)
        self.window.title("📦 Recepción de Materia Prima")
        self.window.geometry("1000x700")
        self.window.transient(parent)
        self.window.grab_set()
        
        # Variables
        self.lotes = []
        self.current_lote_id = None
        self.current_lote_data = None
        
        self.setup_ui()
        self.cargar_lotes()
    
    def setup_ui(self):
        """Configurar interfaz de usuario"""
        # Frame principal
        main_frame = ctk.CTkFrame(self.window)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        title_label = ctk.CTkLabel(
            main_frame,
            text="📦 RECEPCIÓN DE MATERIA PRIMA",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Crear pestañas
        self.tabview = ctk.CTkTabview(main_frame)
        self.tabview.pack(fill="both", expand=True)
        
        # Añadir pestañas
        self.tabview.add("Nuevo Lote")
        self.tabview.add("Lotes Registrados")
        self.tabview.add("Importar desde Excel")
        
        # Configurar cada pestaña
        self.setup_nuevo_lote_tab()
        self.setup_lotes_registrados_tab()
        self.setup_importar_excel_tab()
    
    def setup_nuevo_lote_tab(self):
        """Configurar pestaña de nuevo lote"""
        tab = self.tabview.tab("Nuevo Lote")
        
        # Frame con scroll
        scroll_frame = ctk.CTkScrollableFrame(tab)
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Formulario
        form_frame = ctk.CTkFrame(scroll_frame)
        form_frame.pack(fill="x", padx=10, pady=10)
        
        # Título del formulario
        ctk.CTkLabel(
            form_frame,
            text="📝 Registrar Nuevo Lote de Materia Prima",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(10, 20))
        
        # Código de Lote
        ctk.CTkLabel(
            form_frame,
            text="Código de Lote*:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        self.codigo_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        self.codigo_frame.pack(padx=20, pady=(0, 10), fill="x")
        
        self.codigo_entry = ctk.CTkEntry(
            self.codigo_frame,
            width=250,
            placeholder_text="Ej: MP-2024-001"
        )
        self.codigo_entry.pack(side="left")
        
        ctk.CTkButton(
            self.codigo_frame,
            text="🔢 Generar",
            command=self.generar_codigo_auto,
            width=80
        ).pack(side="left", padx=10)
        
        # Tipo de Papel
        ctk.CTkLabel(
            form_frame,
            text="Tipo de Papel*:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        self.tipo_papel_var = ctk.StringVar(value="blanco")
        tipo_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        tipo_frame.pack(padx=20, pady=(0, 10), fill="x")
        
        ctk.CTkRadioButton(
            tipo_frame,
            text="Blanco",
            variable=self.tipo_papel_var,
            value="blanco"
        ).pack(side="left", padx=5)
        
        ctk.CTkRadioButton(
            tipo_frame,
            text="Marrón",
            variable=self.tipo_papel_var,
            value="marrón"
        ).pack(side="left", padx=5)
        
        # Peso (libras)
        ctk.CTkLabel(
            form_frame,
            text="Peso (libras)*:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        self.peso_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        self.peso_frame.pack(padx=20, pady=(0, 10), fill="x")
        
        self.peso_entry = ctk.CTkEntry(
            self.peso_frame,
            width=200,
            placeholder_text="Ej: 1000.50"
        )
        self.peso_entry.pack(side="left")
        
        ctk.CTkLabel(
            self.peso_frame,
            text="lb",
            font=ctk.CTkFont(size=12)
        ).pack(side="left", padx=10)
        
        # Proveedor
        ctk.CTkLabel(
            form_frame,
            text="Proveedor:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        self.proveedor_entry = ctk.CTkEntry(
            form_frame,
            width=300,
            placeholder_text="Nombre del proveedor"
        )
        self.proveedor_entry.pack(padx=20, pady=(0, 10))
        
        # Observaciones
        ctk.CTkLabel(
            form_frame,
            text="Observaciones:",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        self.observaciones_text = ctk.CTkTextbox(
            form_frame,
            width=300,
            height=100
        )
        self.observaciones_text.pack(padx=20, pady=(0, 20))
        
        # Botones
        button_frame = ctk.CTkFrame(form_frame)
        button_frame.pack(pady=(10, 20))
        
        ctk.CTkButton(
            button_frame,
            text="📥 Registrar Lote",
            command=self.registrar_lote,
            width=180,
            height=40,
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            button_frame,
            text="🔄 Limpiar",
            command=self.limpiar_formulario,
            width=120,
            height=40
        ).pack(side="left", padx=10)
    
    def setup_lotes_registrados_tab(self):
        """Configurar pestaña de lotes registrados"""
        tab = self.tabview.tab("Lotes Registrados")
        
        # Controles superiores
        controls_frame = ctk.CTkFrame(tab)
        controls_frame.pack(fill="x", padx=10, pady=(10, 5))
        
        # Filtros
        ctk.CTkLabel(controls_frame, text="Filtrar:").pack(side="left", padx=5)
        
        self.filtro_estado = ctk.CTkComboBox(
            controls_frame,
            values=["Todos", "disponible", "en_proceso", "terminado"],
            width=120
        )
        self.filtro_estado.set("Todos")
        self.filtro_estado.pack(side="left", padx=5)
        
        self.filtro_tipo = ctk.CTkComboBox(
            controls_frame,
            values=["Todos", "blanco", "marrón"],
            width=120
        )
        self.filtro_tipo.set("Todos")
        self.filtro_tipo.pack(side="left", padx=5)
        
        ctk.CTkButton(
            controls_frame,
            text="🔍 Aplicar",
            command=self.aplicar_filtros,
            width=80
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            controls_frame,
            text="🔄 Actualizar",
            command=self.cargar_lotes,
            width=100
        ).pack(side="right", padx=5)
        
        ctk.CTkButton(
            controls_frame,
            text="📊 Exportar Excel",
            command=self.exportar_excel,
            width=120
        ).pack(side="right", padx=5)
        
        # Treeview para mostrar lotes
        tree_frame = ctk.CTkFrame(tab)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Configurar treeview
        columns = ("ID", "Código Lote", "Tipo Papel", "Peso Inicial", 
                  "Peso Actual", "Estado", "Proveedor", "Fecha")
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=15
        )
        
        # Configurar columnas
        column_widths = [50, 120, 80, 100, 100, 100, 150, 120]
        for col, width in zip(columns, column_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, minwidth=50)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Enlace para selección
        self.tree.bind("<<TreeviewSelect>>", self.on_lote_selected)
        
        # Botones inferiores
        action_frame = ctk.CTkFrame(tab)
        action_frame.pack(fill="x", padx=10, pady=(5, 10))
        
        ctk.CTkButton(
            action_frame,
            text="📝 Ver Detalles",
            command=self.ver_detalles_lote,
            width=120
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            action_frame,
            text="✏️ Editar",
            command=self.editar_lote,
            width=100
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            action_frame,
            text="🧮 Calcular Desperdicio",
            command=self.calcular_desperdicio_lote,
            width=150
        ).pack(side="right", padx=5)
        
        ctk.CTkButton(
            action_frame,
            text="🗑️ Deshabilitar",
            command=self.deshabilitar_lote,
            width=120,
            fg_color="#C62828",
            hover_color="#B71C1C"
        ).pack(side="right", padx=5)
    
    def setup_importar_excel_tab(self):
        """Configurar pestaña de importación desde Excel"""
        tab = self.tabview.tab("Importar desde Excel")
        
        main_frame = ctk.CTkFrame(tab)
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(
            main_frame,
            text="📁 Importar Lotes desde Excel",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(0, 30))
        
        # Instrucciones
        instrucciones = """
        Instrucciones para importar:
        
        1. El archivo Excel debe tener estas columnas:
           • codigo_lote (texto, único)
           • tipo_papel (blanco/marrón)
           • peso_inicial (número > 0)
           • proveedor (texto, opcional)
           • observaciones (texto, opcional)
        
        2. Formatos aceptados: .xlsx o .xls
        
        3. Los lotes duplicados serán ignorados
        
        4. Todos los lotes importados tendrán estado "disponible"
        """
        
        ctk.CTkLabel(
            main_frame,
            text=instrucciones,
            font=ctk.CTkFont(size=12),
            justify="left"
        ).pack(pady=(0, 30))
        
        # Controles de importación
        import_frame = ctk.CTkFrame(main_frame)
        import_frame.pack(fill="x", pady=10)
        
        self.archivo_label = ctk.CTkLabel(
            import_frame,
            text="No se ha seleccionado archivo",
            text_color="#757575",
            font=ctk.CTkFont(size=12)
        )
        self.archivo_label.pack(side="left", padx=20, pady=10)
        
        ctk.CTkButton(
            import_frame,
            text="📂 Seleccionar Excel",
            command=self.seleccionar_archivo_excel,
            width=180
        ).pack(side="right", padx=20, pady=10)
        
        # Vista previa
        preview_frame = ctk.CTkFrame(main_frame)
        preview_frame.pack(fill="both", expand=True, pady=10)
        
        ctk.CTkLabel(
            preview_frame,
            text="Vista previa de datos:",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        self.preview_text = ctk.CTkTextbox(preview_frame, height=150)
        self.preview_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.preview_text.configure(state="disabled")
        
        # Botones de importación
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x", pady=20)
        
        ctk.CTkButton(
            button_frame,
            text="📥 Importar Lotes",
            command=self.importar_lotes_excel,
            width=180,
            height=40,
            fg_color="#2E7D32",
            hover_color="#1B5E20"
        ).pack(side="left", padx=20)
        
        ctk.CTkButton(
            button_frame,
            text="❌ Cancelar",
            command=self.window.destroy,
            width=120,
            height=40
        ).pack(side="right", padx=20)
    
    # ========== MÉTODOS PRINCIPALES ==========
    
    def generar_codigo_auto(self):
        """Generar código de lote automático"""
        try:
            # Formato: MP-YYYYMMDD-XXX
            fecha = datetime.now().strftime("%Y%m%d")
            
            # Buscar lotes del día
            codigos_hoy = []
            for lote in self.lotes:
                if isinstance(lote, dict) and 'codigo_lote' in lote:
                    if f"MP-{fecha}" in lote['codigo_lote']:
                        codigos_hoy.append(lote['codigo_lote'])
            
            # Obtener siguiente número
            if codigos_hoy:
                numeros = []
                for codigo in codigos_hoy:
                    try:
                        partes = codigo.split('-')
                        if len(partes) == 3:
                            num = int(partes[2])
                            numeros.append(num)
                    except:
                        continue
                
                siguiente_num = max(numeros) + 1 if numeros else 1
            else:
                siguiente_num = 1
            
            # Generar código
            codigo = f"MP-{fecha}-{siguiente_num:03d}"
            self.codigo_entry.delete(0, "end")
            self.codigo_entry.insert(0, codigo)
            
        except Exception as e:
            print(f"Error generando código: {e}")
            # Código simple si hay error
            codigo = f"MP-{datetime.now().strftime('%Y%m%d-%H%M')}"
            self.codigo_entry.delete(0, "end")
            self.codigo_entry.insert(0, codigo)
    
    def registrar_lote(self):
        """Registrar nuevo lote de materia prima"""
        try:
            # Validar campos
            codigo = self.codigo_entry.get().strip()
            tipo_papel = self.tipo_papel_var.get()
            peso_str = self.peso_entry.get().strip()
            proveedor = self.proveedor_entry.get().strip()
            observaciones = self.observaciones_text.get("1.0", "end-1c").strip()
            
            if not codigo:
                messagebox.showerror("Error", "El código de lote es obligatorio")
                return
            
            if not peso_str:
                messagebox.showerror("Error", "El peso es obligatorio")
                return
            
            # Validar peso
            try:
                peso = float(peso_str)
                if peso <= 0:
                    messagebox.showerror("Error", "El peso debe ser mayor que cero")
                    return
            except ValueError:
                messagebox.showerror("Error", "El peso debe ser un número válido")
                return
            
            # Validar que el código no exista
            if self.lotes:
                for lote in self.lotes:
                    if isinstance(lote, dict) and lote.get('codigo_lote') == codigo:
                        messagebox.showerror("Error", f"El código {codigo} ya existe")
                        return
            
            # Simular inserción en base de datos (aquí iría la conexión real)
            nuevo_lote = {
                'id': len(self.lotes) + 1,
                'codigo_lote': codigo,
                'tipo_papel': tipo_papel,
                'peso_inicial': peso,
                'peso_actual': peso,
                'proveedor': proveedor,
                'observaciones': observaciones,
                'estado': 'disponible',
                'fecha_recepcion': datetime.now().strftime("%Y-%m-%d %H:%M")
            }
            
            # Agregar a la lista
            self.lotes.append(nuevo_lote)
            
            # Mostrar éxito
            messagebox.showinfo(
                "✅ Éxito",
                f"Lote registrado exitosamente:\n\n"
                f"Código: {codigo}\n"
                f"Tipo: {tipo_papel}\n"
                f"Peso: {peso} lb\n"
                f"Estado: Disponible"
            )
            
            # Limpiar y actualizar
            self.limpiar_formulario()
            self.cargar_lotes()
            self.tabview.set("Lotes Registrados")
            
        except Exception as e:
            messagebox.showerror("❌ Error", f"No se pudo registrar el lote:\n{str(e)}")
    
    def cargar_lotes(self):
        """Cargar lotes en el treeview"""
        try:
            # Limpiar treeview
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Insertar lotes
            for lote in self.lotes:
                if isinstance(lote, dict):
                    self.tree.insert("", "end", values=(
                        lote.get('id', ''),
                        lote.get('codigo_lote', ''),
                        lote.get('tipo_papel', ''),
                        f"{lote.get('peso_inicial', 0):.2f} lb",
                        f"{lote.get('peso_actual', 0):.2f} lb",
                        lote.get('estado', ''),
                        lote.get('proveedor', ''),
                        lote.get('fecha_recepcion', '')[:10] if lote.get('fecha_recepcion') else ''
                    ))
            
            messagebox.showinfo("✅", f"{len(self.lotes)} lotes cargados")
            
        except Exception as e:
            print(f"Error cargando lotes: {e}")
    
    def aplicar_filtros(self):
        """Aplicar filtros a la lista de lotes"""
        try:
            estado = self.filtro_estado.get()
            tipo = self.filtro_tipo.get()
            
            # Limpiar treeview
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Filtrar lotes
            lotes_filtrados = self.lotes
            
            if estado != "Todos":
                lotes_filtrados = [l for l in lotes_filtrados 
                                 if isinstance(l, dict) and l.get('estado') == estado]
            
            if tipo != "Todos":
                lotes_filtrados = [l for l in lotes_filtrados 
                                 if isinstance(l, dict) and l.get('tipo_papel') == tipo]
            
            # Insertar datos filtrados
            for lote in lotes_filtrados:
                self.tree.insert("", "end", values=(
                    lote.get('id', ''),
                    lote.get('codigo_lote', ''),
                    lote.get('tipo_papel', ''),
                    f"{lote.get('peso_inicial', 0):.2f} lb",
                    f"{lote.get('peso_actual', 0):.2f} lb",
                    lote.get('estado', ''),
                    lote.get('proveedor', ''),
                    lote.get('fecha_recepcion', '')[:10] if lote.get('fecha_recepcion') else ''
                ))
            
        except Exception as e:
            messagebox.showerror("Error", f"Error aplicando filtros: {str(e)}")
    
    def on_lote_selected(self, event):
        """Evento al seleccionar un lote en el treeview"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item['values']
            
            if values and len(values) > 0:
                self.current_lote_id = values[0]
                
                # Buscar datos completos del lote
                for lote in self.lotes:
                    if isinstance(lote, dict) and lote.get('id') == self.current_lote_id:
                        self.current_lote_data = lote
                        break
    
    def ver_detalles_lote(self):
        """Ver detalles del lote seleccionado"""
        if not self.current_lote_data:
            messagebox.showwarning("Advertencia", "Seleccione un lote primero")
            return
        
        try:
            lote = self.current_lote_data
            
            # Crear ventana de detalles
            detalles_window = ctk.CTkToplevel(self.window)
            detalles_window.title(f"Detalles Lote: {lote.get('codigo_lote', '')}")
            detalles_window.geometry("500x400")
            
            # Contenido
            contenido = f"""
            📋 DETALLES DEL LOTE
            
            CÓDIGO: {lote.get('codigo_lote', 'N/A')}
            
            • Tipo de Papel: {lote.get('tipo_papel', 'N/A')}
            • Peso Inicial: {lote.get('peso_inicial', 0):.2f} lb
            • Peso Actual: {lote.get('peso_actual', 0):.2f} lb
            • Estado: {lote.get('estado', 'N/A')}
            • Proveedor: {lote.get('proveedor', 'No especificado')}
            • Fecha Recepción: {lote.get('fecha_recepcion', 'N/A')}
            
            OBSERVACIONES:
            {lote.get('observaciones', 'Ninguna')}
            
            🔢 CÁLCULOS:
            • Disponible: {lote.get('peso_actual', 0):.2f} lb
            • Usado: {(lote.get('peso_inicial', 0) - lote.get('peso_actual', 0)):.2f} lb
            """
            
            ctk.CTkLabel(
                detalles_window,
                text=contenido,
                font=ctk.CTkFont(size=12),
                justify="left"
            ).pack(padx=20, pady=20, fill="both", expand=True)
            
            # Botón cerrar
            ctk.CTkButton(
                detalles_window,
                text="Cerrar",
                command=detalles_window.destroy,
                width=100
            ).pack(pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error mostrando detalles: {str(e)}")
    
    def editar_lote(self):
        """Editar lote seleccionado"""
        if not self.current_lote_data:
            messagebox.showwarning("Advertencia", "Seleccione un lote primero")
            return
        
        try:
            lote = self.current_lote_data
            
            # Crear ventana de edición
            edit_window = ctk.CTkToplevel(self.window)
            edit_window.title(f"Editar Lote: {lote.get('codigo_lote', '')}")
            edit_window.geometry("500x500")
            
            # Frame con scroll
            scroll_frame = ctk.CTkScrollableFrame(edit_window)
            scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
            
            # Título
            ctk.CTkLabel(
                scroll_frame,
                text=f"✏️ Editar Lote: {lote.get('codigo_lote', '')}",
                font=ctk.CTkFont(size=16, weight="bold")
            ).pack(pady=(0, 20))
            
            # Código (no editable)
            ctk.CTkLabel(scroll_frame, text="Código:").pack(anchor="w", pady=(10, 0))
            ctk.CTkLabel(
                scroll_frame,
                text=lote.get('codigo_lote', ''),
                font=ctk.CTkFont(size=12, weight="bold")
            ).pack(anchor="w", pady=(0, 10))
            
            # Tipo de papel
            ctk.CTkLabel(scroll_frame, text="Tipo de Papel:").pack(anchor="w", pady=(10, 0))
            tipo_var = ctk.StringVar(value=lote.get('tipo_papel', 'blanco'))
            tipo_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
            tipo_frame.pack(anchor="w", pady=(0, 10))
            
            ctk.CTkRadioButton(
                tipo_frame,
                text="Blanco",
                variable=tipo_var,
                value="blanco"
            ).pack(side="left", padx=5)
            
            ctk.CTkRadioButton(
                tipo_frame,
                text="Marrón",
                variable=tipo_var,
                value="marrón"
            ).pack(side="left", padx=5)
            
            # Proveedor
            ctk.CTkLabel(scroll_frame, text="Proveedor:").pack(anchor="w", pady=(10, 0))
            proveedor_entry = ctk.CTkEntry(scroll_frame, width=300)
            proveedor_entry.insert(0, lote.get('proveedor', ''))
            proveedor_entry.pack(anchor="w", pady=(0, 10))
            
            # Estado
            ctk.CTkLabel(scroll_frame, text="Estado:").pack(anchor="w", pady=(10, 0))
            estado_combo = ctk.CTkComboBox(
                scroll_frame,
                values=["disponible", "en_proceso", "terminado"],
                width=300
            )
            estado_combo.set(lote.get('estado', 'disponible'))
            estado_combo.pack(anchor="w", pady=(0, 10))
            
            # Observaciones
            ctk.CTkLabel(scroll_frame, text="Observaciones:").pack(anchor="w", pady=(10, 0))
            observaciones_text = ctk.CTkTextbox(scroll_frame, width=300, height=100)
            observaciones_text.insert("1.0", lote.get('observaciones', ''))
            observaciones_text.pack(anchor="w", pady=(0, 20))
            
            # Botones
            button_frame = ctk.CTkFrame(scroll_frame)
            button_frame.pack(fill="x", pady=10)
            
            def guardar_cambios():
                try:
                    # Actualizar datos
                    lote['tipo_papel'] = tipo_var.get()
                    lote['proveedor'] = proveedor_entry.get().strip()
                    lote['estado'] = estado_combo.get()
                    lote['observaciones'] = observaciones_text.get("1.0", "end-1c").strip()
                    
                    messagebox.showinfo("✅ Éxito", "Cambios guardados correctamente")
                    edit_window.destroy()
                    self.cargar_lotes()
                    
                except Exception as e:
                    messagebox.showerror("❌ Error", f"Error guardando cambios: {str(e)}")
            
            ctk.CTkButton(
                button_frame,
                text="💾 Guardar",
                command=guardar_cambios,
                width=120,
                fg_color="#2E7D32",
                hover_color="#1B5E20"
            ).pack(side="left", padx=5)
            
            ctk.CTkButton(
                button_frame,
                text="❌ Cancelar",
                command=edit_window.destroy,
                width=120
            ).pack(side="right", padx=5)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error editando lote: {str(e)}")
    
    def calcular_desperdicio_lote(self):
        """Calcular desperdicio del lote seleccionado"""
        if not self.current_lote_data:
            messagebox.showwarning("Advertencia", "Seleccione un lote primero")
            return
        
        try:
            lote = self.current_lote_data
            
            # Cálculos simples
            peso_inicial = lote.get('peso_inicial', 0)
            peso_actual = lote.get('peso_actual', peso_inicial)
            peso_usado = peso_inicial - peso_actual
            
            if peso_inicial > 0:
                desperdicio_porcentaje = (peso_usado / peso_inicial) * 100
            else:
                desperdicio_porcentaje = 0
            
            # Mostrar resultados
            mensaje = f"""
            🧮 CÁLCULO DE DESPERDICIO
            
            Lote: {lote.get('codigo_lote', '')}
            
            Peso Inicial: {peso_inicial:.2f} lb
            Peso Actual: {peso_actual:.2f} lb
            Peso Usado: {peso_usado:.2f} lb
            
            Desperdicio: {desperdicio_porcentaje:.2f}%
            Eficiencia: {100 - desperdicio_porcentaje:.2f}%
            
            Estado: {lote.get('estado', '')}
            
            📊 EVALUACIÓN:
            {self.evaluar_desperdicio(desperdicio_porcentaje)}
            """
            
            messagebox.showinfo("📊 Resultado", mensaje)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error calculando desperdicio: {str(e)}")
    
    def evaluar_desperdicio(self, porcentaje):
        """Evaluar nivel de desperdicio"""
        if porcentaje < 5:
            return "✅ EXCELENTE - Eficiencia óptima"
        elif porcentaje < 10:
            return "🟡 BUENO - Dentro de parámetros aceptables"
        elif porcentaje < 15:
            return "🟠 REGULAR - Considerar mejoras en proceso"
        else:
            return "🔴 CRÍTICO - Necesita atención inmediata"
    
    def deshabilitar_lote(self):
        """Deshabilitar lote seleccionado"""
        if not self.current_lote_data:
            messagebox.showwarning("Advertencia", "Seleccione un lote primero")
            return
        
        try:
            lote = self.current_lote_data
            codigo = lote.get('codigo_lote', '')
            
            if messagebox.askyesno(
                "Confirmar",
                f"¿Está seguro de deshabilitar el lote?\n\n"
                f"Código: {codigo}\n"
                f"Esta acción marcará el lote como inactivo."
            ):
                # Marcar como deshabilitado
                lote['estado'] = 'deshabilitado'
                messagebox.showinfo("✅ Éxito", f"Lote {codigo} deshabilitado")
                self.cargar_lotes()
                
        except Exception as e:
            messagebox.showerror("Error", f"Error deshabilitando lote: {str(e)}")
    
    def seleccionar_archivo_excel(self):
        """Seleccionar archivo Excel para importar"""
        filepath = filedialog.askopenfilename(
            title="Seleccionar archivo Excel",
            filetypes=[
                ("Excel files", "*.xlsx *.xls"),
                ("All files", "*.*")
            ]
        )
        
        if filepath:
            self.archivo_label.configure(text=filepath)
            self.mostrar_vista_previa(filepath)
    
    def mostrar_vista_previa(self, filepath):
        """Mostrar vista previa del archivo Excel"""
        try:
            # Leer archivo Excel
            df = pd.read_excel(filepath)
            
            # Mostrar en el textbox
            self.preview_text.configure(state="normal")
            self.preview_text.delete("1.0", "end")
            
            # Información básica
            self.preview_text.insert("1.0", f"📄 ARCHIVO: {Path(filepath).name}\n")
            self.preview_text.insert("2.0", f"📊 FILAS: {len(df)}\n")
            self.preview_text.insert("3.0", f"📋 COLUMNAS: {len(df.columns)}\n\n")
            
            # Columnas
            self.preview_text.insert("4.0", "📌 COLUMNAS DETECTADAS:\n")
            for i, col in enumerate(df.columns, 1):
                self.preview_text.insert("end", f"  {i}. {col}\n")
            
            self.preview_text.insert("end", "\n📝 PRIMERAS FILAS:\n")
            
            # Primeras filas como texto
            preview = df.head(5).to_string()
            self.preview_text.insert("end", preview)
            
            self.preview_text.configure(state="disabled")
            
        except Exception as e:
            self.preview_text.configure(state="normal")
            self.preview_text.delete("1.0", "end")
            self.preview_text.insert("1.0", f"❌ Error leyendo archivo:\n{str(e)}")
            self.preview_text.configure(state="disabled")
    
    def importar_lotes_excel(self):
        """Importar lotes desde archivo Excel"""
        filepath = self.archivo_label.cget("text")
        
        if not filepath or filepath == "No se ha seleccionado archivo":
            messagebox.showwarning("Advertencia", "Seleccione un archivo Excel primero")
            return
        
        try:
            # Leer Excel
            df = pd.read_excel(filepath)
            
            # Validar columnas mínimas
            columnas_requeridas = ['codigo_lote', 'tipo_papel', 'peso_inicial']
            for col in columnas_requeridas:
                if col not in df.columns:
                    messagebox.showerror("Error", f"Falta columna requerida: {col}")
                    return
            
            # Contadores
            importados = 0
            duplicados = 0
            errores = []
            
            # Procesar cada fila
            for index, row in df.iterrows():
                try:
                    # Validar datos
                    codigo = str(row['codigo_lote']).strip()
                    tipo_papel = str(row['tipo_papel']).strip().lower()
                    peso = float(row['peso_inicial'])
                    
                    # Validaciones
                    if not codigo:
                        errores.append(f"Fila {index+2}: Código vacío")
                        continue
                    
                    if tipo_papel not in ['blanco', 'marrón']:
                        errores.append(f"Fila {index+2}: Tipo papel inválido '{tipo_papel}'")
                        continue
                    
                    if peso <= 0:
                        errores.append(f"Fila {index+2}: Peso debe ser > 0")
                        continue
                    
                    # Verificar duplicado
                    duplicado = False
                    for lote in self.lotes:
                        if isinstance(lote, dict) and lote.get('codigo_lote') == codigo:
                            duplicado = True
                            break
                    
                    if duplicado:
                        duplicados += 1
                        continue
                    
                    # Crear nuevo lote
                    nuevo_lote = {
                        'id': len(self.lotes) + 1,
                        'codigo_lote': codigo,
                        'tipo_papel': tipo_papel,
                        'peso_inicial': peso,
                        'peso_actual': peso,
                        'proveedor': str(row.get('proveedor', '')).strip(),
                        'observaciones': str(row.get('observaciones', '')).strip(),
                        'estado': 'disponible',
                        'fecha_recepcion': datetime.now().strftime("%Y-%m-%d %H:%M")
                    }
                    
                    # Agregar
                    self.lotes.append(nuevo_lote)
                    importados += 1
                    
                except Exception as e:
                    errores.append(f"Fila {index+2}: {str(e)}")
            
            # Mostrar resultados
            mensaje = f"""
            📊 RESULTADO DE IMPORTACIÓN
            
            ✅ Lotes importados: {importados}
            ⚠️  Lotes duplicados (omitidos): {duplicados}
            ❌ Errores: {len(errores)}
            
            Total procesado: {len(df)} filas
            """
            
            if errores:
                mensaje += "\n\n📝 ERRORES ENCONTRADOS:\n"
                for error in errores[:5]:  # Mostrar solo primeros 5 errores
                    mensaje += f"• {error}\n"
                
                if len(errores) > 5:
                    mensaje += f"... y {len(errores) - 5} errores más\n"
            
            messagebox.showinfo("✅ Importación Completa", mensaje)
            
            if importados > 0:
                self.cargar_lotes()
                self.tabview.set("Lotes Registrados")
                self.archivo_label.configure(text="No se ha seleccionado archivo")
                self.preview_text.configure(state="normal")
                self.preview_text.delete("1.0", "end")
                self.preview_text.configure(state="disabled")
            
        except Exception as e:
            messagebox.showerror("❌ Error", f"Error importando archivo:\n{str(e)}")
    
    def exportar_excel(self):
        """Exportar lotes a Excel"""
        try:
            if not self.lotes:
                messagebox.showwarning("Advertencia", "No hay lotes para exportar")
                return
            
            # Seleccionar ubicación
            filepath = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                initialfile=f"lotes_materia_prima_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            )
            
            if not filepath:
                return
            
            # Preparar datos
            datos = []
            for lote in self.lotes:
                if isinstance(lote, dict):
                    datos.append({
                        'codigo_lote': lote.get('codigo_lote', ''),
                        'tipo_papel': lote.get('tipo_papel', ''),
                        'peso_inicial': lote.get('peso_inicial', 0),
                        'peso_actual': lote.get('peso_actual', 0),
                        'estado': lote.get('estado', ''),
                        'proveedor': lote.get('proveedor', ''),
                        'observaciones': lote.get('observaciones', ''),
                        'fecha_recepcion': lote.get('fecha_recepcion', '')
                    })
            
            # Crear DataFrame y guardar
            df = pd.DataFrame(datos)
            df.to_excel(filepath, index=False)
            
            messagebox.showinfo(
                "✅ Éxito",
                f"Lotes exportados exitosamente:\n\n"
                f"📄 Archivo: {Path(filepath).name}\n"
                f"📊 Lotes: {len(datos)}\n"
                f"📁 Ubicación: {filepath}"
            )
            
        except Exception as e:
            messagebox.showerror("❌ Error", f"Error exportando a Excel:\n{str(e)}")
    
    def limpiar_formulario(self):
        """Limpiar formulario de registro"""
        self.codigo_entry.delete(0, "end")
        self.tipo_papel_var.set("blanco")
        self.peso_entry.delete(0, "end")
        self.proveedor_entry.delete(0, "end")
        self.observaciones_text.delete("1.0", "end")