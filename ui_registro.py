"""
Panel de registro de entrada y salida.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from typing import Callable
import config
import utils


class RegistroPanel(ttk.Frame):
    """Panel para registrar entrada y salida de empleados."""
    
    def __init__(self, parent, db, refresh_callback: Callable = None):
        """
        Inicializa el panel de registro.
        
        Args:
            parent: Widget padre
            db: Instancia de Database
            refresh_callback: Función a llamar cuando se actualicen datos
        """
        super().__init__(parent)
        self.db = db
        self.refresh_callback = refresh_callback
        self.empleado_actual = None
        self.search_after_id = None  # Para debounce de búsqueda
        
        self.crear_widgets()
        self.actualizar_reloj()
        self.cargar_registros_hoy()
    
    def crear_widgets(self):
        """Crea los widgets del panel."""
        # Frame principal con padding
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # ==================== TÍTULO Y RELOJ ====================
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        titulo = ttk.Label(
            header_frame,
            text="Registro de Asistencia",
            font=("Segoe UI", 24, "bold")
        )
        titulo.pack(side=tk.LEFT)
        
        # Reloj
        self.reloj_label = ttk.Label(
            header_frame,
            text="",
            font=("Segoe UI", 16)
        )
        self.reloj_label.pack(side=tk.RIGHT)
        
        # ==================== INGRESO DE CÓDIGO ====================
        codigo_frame = ttk.LabelFrame(
            main_frame,
            text="Ingrese Código de Empleado",
            padding="15"
        )
        codigo_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Campo de código
        codigo_input_frame = ttk.Frame(codigo_frame)
        codigo_input_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(
            codigo_input_frame,
            text="Código:",
            font=("Segoe UI", 12)
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.codigo_var = tk.StringVar()
        self.codigo_entry = ttk.Entry(
            codigo_input_frame,
            textvariable=self.codigo_var,
            font=("Segoe UI", 16, "bold"),
            width=20
        )
        self.codigo_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.codigo_entry.focus()
        
        # Convertir a mayúsculas y buscar automáticamente
        self.codigo_var.trace('w', self.on_codigo_changed)
        self.codigo_entry.bind('<Return>', lambda e: self.buscar_empleado())
        
        # Información del empleado encontrado
        self.info_empleado_label = ttk.Label(
            codigo_frame,
            text="Digite el código y presione Enter",
            font=("Segoe UI", 11),
            foreground="gray"
        )
        self.info_empleado_label.pack(pady=5)
        
        # Estado del empleado
        self.estado_label = ttk.Label(
            codigo_frame,
            text="",
            font=("Segoe UI", 11, "bold")
        )
        self.estado_label.pack(pady=5)
        
        # ==================== BOTONES DE ENTRADA/SALIDA ====================
        botones_frame = ttk.Frame(main_frame)
        botones_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Configurar columnas para centrar botones
        botones_frame.columnconfigure(0, weight=1)
        botones_frame.columnconfigure(1, weight=0)
        botones_frame.columnconfigure(2, weight=0)
        botones_frame.columnconfigure(3, weight=1)
        
        # Botón ENTRADA
        self.btn_entrada = tk.Button(
            botones_frame,
            text="✓ ENTRADA",
            font=("Segoe UI", 16, "bold"),
            bg=config.BUTTON_ENTRADA_BG,
            fg="white",
            width=15,
            height=3,
            cursor="hand2",
            relief=tk.RAISED,
            bd=3,
            command=self.registrar_entrada,
            state=tk.DISABLED
        )
        self.btn_entrada.grid(row=0, column=1, padx=10)
        
        # Botón SALIDA
        self.btn_salida = tk.Button(
            botones_frame,
            text="✗ SALIDA",
            font=("Segoe UI", 16, "bold"),
            bg=config.BUTTON_SALIDA_BG,
            fg="white",
            width=15,
            height=3,
            cursor="hand2",
            relief=tk.RAISED,
            bd=3,
            command=self.registrar_salida,
            state=tk.DISABLED
        )
        self.btn_salida.grid(row=0, column=2, padx=10)
        
        # ==================== REGISTROS DEL DÍA ====================
        registros_frame = ttk.LabelFrame(
            main_frame,
            text="Últimos Registros de Hoy",
            padding="15"
        )
        registros_frame.pack(fill=tk.BOTH, expand=True)
        
        # Crear Treeview
        columnas = ("empleado", "tipo", "hora")
        self.tree_registros = ttk.Treeview(
            registros_frame,
            columns=columnas,
            show="headings",
            height=10
        )
        
        # Configurar columnas
        self.tree_registros.heading("empleado", text="Empleado")
        self.tree_registros.heading("tipo", text="Tipo")
        self.tree_registros.heading("hora", text="Hora")
        
        self.tree_registros.column("empleado", width=300)
        self.tree_registros.column("tipo", width=100, anchor=tk.CENTER)
        self.tree_registros.column("hora", width=150, anchor=tk.CENTER)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(
            registros_frame,
            orient=tk.VERTICAL,
            command=self.tree_registros.yview
        )
        self.tree_registros.configure(yscrollcommand=scrollbar.set)
        
        # Empaquetar
        self.tree_registros.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Botón actualizar
        btn_actualizar = ttk.Button(
            registros_frame,
            text="🔄 Actualizar",
            command=self.cargar_registros_hoy
        )
        btn_actualizar.pack(pady=(10, 0))
    
    def actualizar_reloj(self):
        """Actualiza el reloj en tiempo real."""
        hora_actual = utils.obtener_fecha_hora_actual()
        self.reloj_label.config(text=hora_actual)
        # Actualizar cada segundo
        self.after(1000, self.actualizar_reloj)
    
    def on_codigo_changed(self, *args):
        """Maneja cambios en el campo de código."""
        # Convertir a mayúsculas
        codigo = self.codigo_var.get().upper()
        if codigo != self.codigo_var.get():
            self.codigo_var.set(codigo)
            return
        
        # Cancelar búsqueda anterior si existe
        if self.search_after_id:
            self.after_cancel(self.search_after_id)
        
        # Si el código está vacío, limpiar
        if not codigo:
            self.limpiar_empleado()
            return
        
        # Buscar después de 500ms sin teclear (debounce)
        self.search_after_id = self.after(500, self.buscar_empleado)
    
    def buscar_empleado(self):
        """Busca un empleado por código."""
        codigo = self.codigo_var.get().strip()
        
        if not codigo:
            self.limpiar_empleado()
            return
        
        # Buscar empleado
        empleado = self.db.obtener_empleado_por_codigo(codigo)
        
        if empleado:
            self.empleado_actual = empleado
            nombre_completo = f"{empleado['apellido']}, {empleado['nombre']}"
            
            # Mostrar información
            self.info_empleado_label.config(
                text=f"✓ {nombre_completo}",
                foreground=config.COLOR_SUCCESS
            )
            
            # Actualizar estado
            self.actualizar_estado_empleado()
            
            # Habilitar botones
            self.btn_entrada.config(state=tk.NORMAL)
            self.btn_salida.config(state=tk.NORMAL)
        else:
            self.empleado_actual = None
            self.info_empleado_label.config(
                text=f"✗ Código '{codigo}' no encontrado",
                foreground=config.COLOR_DANGER
            )
            self.estado_label.config(text="")
            
            # Deshabilitar botones
            self.btn_entrada.config(state=tk.DISABLED)
            self.btn_salida.config(state=tk.DISABLED)
    
    def limpiar_empleado(self):
        """Limpia la información del empleado."""
        self.empleado_actual = None
        self.info_empleado_label.config(
            text="Digite el código y presione Enter",
            foreground="gray"
        )
        self.estado_label.config(text="")
        self.btn_entrada.config(state=tk.DISABLED)
        self.btn_salida.config(state=tk.DISABLED)
    
    def actualizar_estado_empleado(self):
        """Actualiza el estado del empleado seleccionado."""
        if not self.empleado_actual:
            return
        
        estado = self.db.obtener_estado_empleado(self.empleado_actual['id'])
        
        if estado == 'dentro':
            self.estado_label.config(
                text="● DENTRO - El empleado ya registró su entrada",
                foreground=config.COLOR_SUCCESS
            )
        elif estado == 'fuera':
            self.estado_label.config(
                text="○ FUERA - El empleado puede registrar entrada",
                foreground=config.COLOR_DANGER
            )
        else:
            self.estado_label.config(
                text="○ SIN REGISTRO - Sin registros previos",
                foreground=config.COLOR_TEXT
            )
    
    def registrar_entrada(self):
        """Registra la entrada de un empleado."""
        if not self.empleado_actual:
            messagebox.showwarning(
                "Advertencia",
                "Por favor, ingrese un código válido"
            )
            return
        
        exito, mensaje = self.db.registrar_entrada_salida(
            self.empleado_actual['id'],
            'entrada'
        )
        
        if exito:
            messagebox.showinfo("Éxito", mensaje)
            self.actualizar_estado_empleado()
            self.cargar_registros_hoy()
            if self.refresh_callback:
                self.refresh_callback()
            
            # Limpiar código para siguiente registro
            self.codigo_var.set("")
            self.codigo_entry.focus()
        else:
            messagebox.showerror("Error", mensaje)
    
    def registrar_salida(self):
        """Registra la salida de un empleado."""
        if not self.empleado_actual:
            messagebox.showwarning(
                "Advertencia",
                "Por favor, ingrese un código válido"
            )
            return
        
        exito, mensaje = self.db.registrar_entrada_salida(
            self.empleado_actual['id'],
            'salida'
        )
        
        if exito:
            messagebox.showinfo("Éxito", mensaje)
            self.actualizar_estado_empleado()
            self.cargar_registros_hoy()
            if self.refresh_callback:
                self.refresh_callback()
            
            # Limpiar código para siguiente registro
            self.codigo_var.set("")
            self.codigo_entry.focus()
        else:
            messagebox.showerror("Error", mensaje)
    
    def cargar_registros_hoy(self):
        """Carga los registros del día en la tabla."""
        # Limpiar tabla
        for item in self.tree_registros.get_children():
            self.tree_registros.delete(item)
        
        # Obtener registros
        registros = self.db.obtener_registros_hoy(limite=20)
        
        # Insertar en tabla
        for registro in registros:
            empleado = f"{registro['apellido']}, {registro['nombre']}"
            tipo = registro['tipo'].upper()
            hora = utils.formatear_fecha_hora(
                registro['fecha_hora'],
                config.DISPLAY_TIME_FORMAT
            )
            
            # Color según tipo
            tag = 'entrada' if registro['tipo'] == 'entrada' else 'salida'
            
            self.tree_registros.insert(
                "",
                tk.END,
                values=(empleado, tipo, hora),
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
    
    def refresh(self):
        """Refresca el panel."""
        self.cargar_registros_hoy()
        # Re-buscar empleado si hay código
        if self.codigo_var.get():
            self.buscar_empleado()
