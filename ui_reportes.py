"""
Panel de reportes y estadísticas.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
import config
import utils


class ReportesPanel(ttk.Frame):
    """Panel para generar reportes."""
    
    def __init__(self, parent, db):
        """
        Inicializa el panel de reportes.
        
        Args:
            parent: Widget padre
            db: Instancia de Database
        """
        super().__init__(parent)
        self.db = db
        self.registros_actuales = []
        
        self.crear_widgets()
    
    def crear_widgets(self):
        """Crea los widgets del panel."""
        # Frame principal con padding
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # ==================== TÍTULO ====================
        titulo = ttk.Label(
            main_frame,
            text="Reportes de Asistencia",
            font=("Segoe UI", 24, "bold")
        )
        titulo.pack(pady=(0, 20))
        
        # ==================== FILTROS ====================
        filtros_frame = ttk.LabelFrame(
            main_frame,
            text="Filtros",
            padding="15"
        )
        filtros_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Grid para filtros
        filtros_frame.columnconfigure(1, weight=1)
        filtros_frame.columnconfigure(3, weight=1)
        
        # Fecha inicio
        ttk.Label(filtros_frame, text="Fecha Inicio:").grid(
            row=0, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        self.fecha_inicio_var = tk.StringVar(value=utils.obtener_fecha_actual())
        self.fecha_inicio_entry = ttk.Entry(
            filtros_frame,
            textvariable=self.fecha_inicio_var,
            font=("Segoe UI", 10)
        )
        self.fecha_inicio_entry.grid(row=0, column=1, sticky=tk.EW, pady=5, padx=(0, 20))
        
        # Fecha fin
        ttk.Label(filtros_frame, text="Fecha Fin:").grid(
            row=0, column=2, sticky=tk.W, pady=5, padx=(0, 10)
        )
        self.fecha_fin_var = tk.StringVar(value=utils.obtener_fecha_actual())
        self.fecha_fin_entry = ttk.Entry(
            filtros_frame,
            textvariable=self.fecha_fin_var,
            font=("Segoe UI", 10)
        )
        self.fecha_fin_entry.grid(row=0, column=3, sticky=tk.EW, pady=5)
        
        # Empleado
        ttk.Label(filtros_frame, text="Empleado:").grid(
            row=1, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        self.empleado_var = tk.StringVar()
        self.empleado_combo = ttk.Combobox(
            filtros_frame,
            textvariable=self.empleado_var,
            font=("Segoe UI", 10),
            state="readonly"
        )
        self.empleado_combo.grid(row=1, column=1, columnspan=3, sticky=tk.EW, pady=5)
        
        self.cargar_empleados()
        
        # Botones de filtro rápido
        botones_rapidos_frame = ttk.Frame(filtros_frame)
        botones_rapidos_frame.grid(row=2, column=0, columnspan=4, pady=(10, 5))
        
        ttk.Button(
            botones_rapidos_frame,
            text="Hoy",
            command=self.filtro_hoy
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            botones_rapidos_frame,
            text="Esta Semana",
            command=self.filtro_semana
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            botones_rapidos_frame,
            text="Este Mes",
            command=self.filtro_mes
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            botones_rapidos_frame,
            text="🔍 Buscar",
            command=self.buscar_registros
        ).pack(side=tk.LEFT, padx=5)
        
        # ==================== ESTADÍSTICAS ====================
        stats_frame = ttk.LabelFrame(
            main_frame,
            text="Estadísticas",
            padding="15"
        )
        stats_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.stats_label = ttk.Label(
            stats_frame,
            text="Seleccione un rango de fechas y presione Buscar",
            font=("Segoe UI", 10)
        )
        self.stats_label.pack()
        
        # ==================== TABLA DE REGISTROS ====================
        tabla_frame = ttk.LabelFrame(
            main_frame,
            text="Registros",
            padding="15"
        )
        tabla_frame.pack(fill=tk.BOTH, expand=True)
        
        # Crear Treeview
        columnas = ("fecha_hora", "empleado", "documento", "tipo")
        self.tree_registros = ttk.Treeview(
            tabla_frame,
            columns=columnas,
            show="headings",
            height=12
        )
        
        # Configurar columnas
        self.tree_registros.heading("fecha_hora", text="Fecha y Hora")
        self.tree_registros.heading("empleado", text="Empleado")
        self.tree_registros.heading("documento", text="Documento")
        self.tree_registros.heading("tipo", text="Tipo")
        
        self.tree_registros.column("fecha_hora", width=180)
        self.tree_registros.column("empleado", width=250)
        self.tree_registros.column("documento", width=120)
        self.tree_registros.column("tipo", width=100, anchor=tk.CENTER)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(
            tabla_frame,
            orient=tk.VERTICAL,
            command=self.tree_registros.yview
        )
        self.tree_registros.configure(yscrollcommand=scrollbar.set)
        
        # Empaquetar
        self.tree_registros.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # ==================== BOTONES DE EXPORTACIÓN ====================
        export_frame = ttk.Frame(tabla_frame)
        export_frame.pack(pady=(10, 0))
        
        ttk.Button(
            export_frame,
            text="📄 Exportar a CSV",
            command=self.exportar_csv
        ).pack(side=tk.LEFT, padx=5)
    
    def cargar_empleados(self):
        """Carga la lista de empleados en el combobox."""
        empleados = self.db.obtener_empleados(solo_activos=True)
        
        self.empleados_dict = {"Todos los empleados": None}
        empleados_lista = ["Todos los empleados"]
        
        for emp in empleados:
            nombre_completo = f"{emp['apellido']}, {emp['nombre']}"
            empleados_lista.append(nombre_completo)
            self.empleados_dict[nombre_completo] = emp['id']
        
        self.empleado_combo['values'] = empleados_lista
        self.empleado_combo.current(0)
    
    def filtro_hoy(self):
        """Establece el filtro para hoy."""
        hoy = utils.obtener_fecha_actual()
        self.fecha_inicio_var.set(hoy)
        self.fecha_fin_var.set(hoy)
    
    def filtro_semana(self):
        """Establece el filtro para esta semana."""
        hoy = datetime.now()
        inicio_semana = hoy - timedelta(days=hoy.weekday())
        
        self.fecha_inicio_var.set(inicio_semana.strftime(config.DATE_FORMAT))
        self.fecha_fin_var.set(utils.obtener_fecha_actual())
    
    def filtro_mes(self):
        """Establece el filtro para este mes."""
        hoy = datetime.now()
        inicio_mes = hoy.replace(day=1)
        
        self.fecha_inicio_var.set(inicio_mes.strftime(config.DATE_FORMAT))
        self.fecha_fin_var.set(utils.obtener_fecha_actual())
    
    def buscar_registros(self):
        """Busca registros según los filtros."""
        fecha_inicio = self.fecha_inicio_var.get()
        fecha_fin = self.fecha_fin_var.get()
        empleado_seleccionado = self.empleado_var.get()
        
        # Obtener ID de empleado si no es "Todos"
        empleado_id = self.empleados_dict.get(empleado_seleccionado)
        
        # Obtener registros
        self.registros_actuales = self.db.obtener_registros(
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            empleado_id=empleado_id
        )
        
        # Mostrar en tabla
        self.mostrar_registros()
        
        # Calcular estadísticas
        self.calcular_estadisticas()
    
    def mostrar_registros(self):
        """Muestra los registros en la tabla."""
        # Limpiar tabla
        for item in self.tree_registros.get_children():
            self.tree_registros.delete(item)
        
        # Insertar registros
        for registro in self.registros_actuales:
            empleado = f"{registro['apellido']}, {registro['nombre']}"
            fecha_hora = utils.formatear_fecha_hora(registro['fecha_hora'])
            tipo = registro['tipo'].upper()
            
            # Color según tipo
            tag = 'entrada' if registro['tipo'] == 'entrada' else 'salida'
            
            self.tree_registros.insert(
                "",
                tk.END,
                values=(fecha_hora, empleado, registro['documento'], tipo),
                tags=(tag,)
            )
        
        # Configurar colores
        self.tree_registros.tag_configure(
            'entrada',
            foreground=config.COLOR_SUCCESS
        )
        self.tree_registros.tag_configure(
            'salida',
            foreground=config.COLOR_DANGER
        )
    
    def calcular_estadisticas(self):
        """Calcula y muestra estadísticas de los registros."""
        if not self.registros_actuales:
            self.stats_label.config(
                text="No se encontraron registros para el período seleccionado"
            )
            return
        
        total_registros = len(self.registros_actuales)
        entradas = sum(1 for r in self.registros_actuales if r['tipo'] == 'entrada')
        salidas = sum(1 for r in self.registros_actuales if r['tipo'] == 'salida')
        
        # Calcular horas trabajadas
        stats = utils.calcular_horas_trabajadas(self.registros_actuales)
        
        texto_stats = (
            f"Total de registros: {total_registros} | "
            f"Entradas: {entradas} | "
            f"Salidas: {salidas} | "
            f"Días trabajados: {stats['dias_trabajados']} | "
            f"Horas totales: {stats['total_horas']}h {stats['total_minutos']}m"
        )
        
        if stats['entradas_sin_salida'] > 0:
            texto_stats += f" | ⚠️ {stats['entradas_sin_salida']} entrada(s) sin salida"
        
        self.stats_label.config(text=texto_stats)
    
    def exportar_csv(self):
        """Exporta los registros actuales a CSV."""
        if not self.registros_actuales:
            messagebox.showwarning(
                "Advertencia",
                "No hay registros para exportar. Primero realice una búsqueda."
            )
            return
        
        # Solicitar ubicación de archivo
        archivo = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"reporte_asistencia_{utils.obtener_fecha_actual()}.csv"
        )
        
        if archivo:
            exito, mensaje = utils.exportar_a_csv(self.registros_actuales, archivo)
            
            if exito:
                messagebox.showinfo("Éxito", mensaje)
            else:
                messagebox.showerror("Error", mensaje)
    
    def refresh(self):
        """Refresca el panel."""
        self.cargar_empleados()
