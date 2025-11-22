"""
Panel de gestión de empleados.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import config
import utils


class EmpleadosPanel(ttk.Frame):
    """Panel para gestionar empleados."""
    
    def __init__(self, parent, db, refresh_callback=None):
        """
        Inicializa el panel de empleados.
        
        Args:
            parent: Widget padre
            db: Instancia de Database
            refresh_callback: Función a llamar cuando se actualicen datos
        """
        super().__init__(parent)
        self.db = db
        self.refresh_callback = refresh_callback
        self.empleado_seleccionado_id = None
        
        self.crear_widgets()
        self.cargar_empleados()
    
    def crear_widgets(self):
        """Crea los widgets del panel."""
        # Frame principal con padding
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # ==================== TÍTULO ====================
        titulo = ttk.Label(
            main_frame,
            text="Gestión de Empleados",
            font=("Segoe UI", 24, "bold")
        )
        titulo.pack(pady=(0, 20))
        
        # ==================== FORMULARIO ====================
        form_frame = ttk.LabelFrame(
            main_frame,
            text="Datos del Empleado",
            padding="15"
        )
        form_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Grid para formulario
        form_frame.columnconfigure(1, weight=1)
        
        # Código
        ttk.Label(form_frame, text="Código:").grid(
            row=0, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        self.codigo_var = tk.StringVar()
        self.codigo_entry = ttk.Entry(
            form_frame,
            textvariable=self.codigo_var,
            font=("Segoe UI", 10, "bold")
        )
        self.codigo_entry.grid(row=0, column=1, sticky=tk.EW, pady=5)
        # Convertir a mayúsculas automáticamente
        self.codigo_var.trace('w', lambda *args: self.codigo_var.set(self.codigo_var.get().upper()))
        
        # Nombre
        ttk.Label(form_frame, text="Nombre:").grid(
            row=1, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        self.nombre_var = tk.StringVar()
        self.nombre_entry = ttk.Entry(
            form_frame,
            textvariable=self.nombre_var,
            font=("Segoe UI", 10)
        )
        self.nombre_entry.grid(row=1, column=1, sticky=tk.EW, pady=5)
        
        # Apellido
        ttk.Label(form_frame, text="Apellido:").grid(
            row=2, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        self.apellido_var = tk.StringVar()
        self.apellido_entry = ttk.Entry(
            form_frame,
            textvariable=self.apellido_var,
            font=("Segoe UI", 10)
        )
        self.apellido_entry.grid(row=2, column=1, sticky=tk.EW, pady=5)
        
        # Documento
        ttk.Label(form_frame, text="Documento:").grid(
            row=3, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        self.documento_var = tk.StringVar()
        self.documento_entry = ttk.Entry(
            form_frame,
            textvariable=self.documento_var,
            font=("Segoe UI", 10)
        )
        self.documento_entry.grid(row=3, column=1, sticky=tk.EW, pady=5)
        
        # Cargo
        ttk.Label(form_frame, text="Cargo:").grid(
            row=4, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        self.cargo_var = tk.StringVar()
        self.cargo_entry = ttk.Entry(
            form_frame,
            textvariable=self.cargo_var,
            font=("Segoe UI", 10)
        )
        self.cargo_entry.grid(row=4, column=1, sticky=tk.EW, pady=5)
        
        # Botones del formulario
        botones_form_frame = ttk.Frame(form_frame)
        botones_form_frame.grid(row=5, column=0, columnspan=2, pady=(15, 5))
        
        ttk.Button(
            botones_form_frame,
            text="➕ Agregar",
            command=self.agregar_empleado
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            botones_form_frame,
            text="✏️ Actualizar",
            command=self.actualizar_empleado
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            botones_form_frame,
            text="🗑️ Eliminar",
            command=self.eliminar_empleado
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            botones_form_frame,
            text="🔄 Limpiar",
            command=self.limpiar_formulario
        ).pack(side=tk.LEFT, padx=5)
        
        # ==================== BÚSQUEDA ====================
        busqueda_frame = ttk.Frame(main_frame)
        busqueda_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(busqueda_frame, text="Buscar:").pack(side=tk.LEFT, padx=(0, 10))
        
        self.busqueda_var = tk.StringVar()
        self.busqueda_var.trace('w', self.filtrar_empleados)
        busqueda_entry = ttk.Entry(
            busqueda_frame,
            textvariable=self.busqueda_var,
            font=("Segoe UI", 10),
            width=40
        )
        busqueda_entry.pack(side=tk.LEFT)
        
        # ==================== TABLA DE EMPLEADOS ====================
        tabla_frame = ttk.LabelFrame(
            main_frame,
            text="Lista de Empleados",
            padding="15"
        )
        tabla_frame.pack(fill=tk.BOTH, expand=True)
        
        # Crear Treeview
        columnas = ("id", "codigo", "nombre", "apellido", "documento", "cargo")
        self.tree_empleados = ttk.Treeview(
            tabla_frame,
            columns=columnas,
            show="headings",
            height=12
        )
        
        # Configurar columnas
        self.tree_empleados.heading("id", text="ID")
        self.tree_empleados.heading("codigo", text="Código")
        self.tree_empleados.heading("nombre", text="Nombre")
        self.tree_empleados.heading("apellido", text="Apellido")
        self.tree_empleados.heading("documento", text="Documento")
        self.tree_empleados.heading("cargo", text="Cargo")
        
        self.tree_empleados.column("id", width=40, anchor=tk.CENTER)
        self.tree_empleados.column("codigo", width=100, anchor=tk.CENTER)
        self.tree_empleados.column("nombre", width=130)
        self.tree_empleados.column("apellido", width=130)
        self.tree_empleados.column("documento", width=110)
        self.tree_empleados.column("cargo", width=130)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(
            tabla_frame,
            orient=tk.VERTICAL,
            command=self.tree_empleados.yview
        )
        self.tree_empleados.configure(yscrollcommand=scrollbar.set)
        
        # Empaquetar
        self.tree_empleados.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind para selección
        self.tree_empleados.bind("<<TreeviewSelect>>", self.on_empleado_seleccionado)
    
    def cargar_empleados(self):
        """Carga los empleados en la tabla."""
        # Limpiar tabla
        for item in self.tree_empleados.get_children():
            self.tree_empleados.delete(item)
        
        # Obtener empleados
        empleados = self.db.obtener_empleados(solo_activos=True)
        
        # Insertar en tabla
        for emp in empleados:
            self.tree_empleados.insert(
                "",
                tk.END,
                values=(
                    emp['id'],
                    emp.get('codigo', ''),
                    emp['nombre'],
                    emp['apellido'],
                    emp['documento'],
                    emp['cargo']
                )
            )
    
    def filtrar_empleados(self, *args):
        """Filtra empleados según el texto de búsqueda."""
        busqueda = self.busqueda_var.get().lower()
        
        # Limpiar tabla
        for item in self.tree_empleados.get_children():
            self.tree_empleados.delete(item)
        
        # Obtener empleados
        empleados = self.db.obtener_empleados(solo_activos=True)
        
        # Filtrar e insertar
        for emp in empleados:
            # Buscar en código, nombre, apellido o documento
            if (busqueda in emp.get('codigo', '').lower() or
                busqueda in emp['nombre'].lower() or
                busqueda in emp['apellido'].lower() or
                busqueda in emp['documento'].lower()):
                
                self.tree_empleados.insert(
                    "",
                    tk.END,
                    values=(
                        emp['id'],
                        emp.get('codigo', ''),
                        emp['nombre'],
                        emp['apellido'],
                        emp['documento'],
                        emp['cargo']
                    )
                )
    
    def on_empleado_seleccionado(self, event):
        """Maneja la selección de un empleado en la tabla."""
        seleccion = self.tree_empleados.selection()
        
        if seleccion:
            item = self.tree_empleados.item(seleccion[0])
            valores = item['values']
            
            self.empleado_seleccionado_id = valores[0]
            
            # Llenar formulario
            self.codigo_var.set(valores[1])
            self.nombre_var.set(valores[2])
            self.apellido_var.set(valores[3])
            self.documento_var.set(valores[4])
            self.cargo_var.set(valores[5])
    
    def limpiar_formulario(self):
        """Limpia el formulario."""
        self.codigo_var.set("")
        self.nombre_var.set("")
        self.apellido_var.set("")
        self.documento_var.set("")
        self.cargo_var.set("")
        self.empleado_seleccionado_id = None
        
        # Deseleccionar en tabla
        for item in self.tree_empleados.selection():
            self.tree_empleados.selection_remove(item)
    
    def validar_formulario(self):
        """Valida los datos del formulario."""
        codigo = self.codigo_var.get().strip()
        nombre = self.nombre_var.get().strip()
        apellido = self.apellido_var.get().strip()
        documento = self.documento_var.get().strip()
        
        # Validar código
        valido, mensaje = utils.validar_codigo(codigo)
        if not valido:
            messagebox.showerror("Error de Validación", mensaje)
            return False
        
        # Validar nombre
        valido, mensaje = utils.validar_nombre(nombre)
        if not valido:
            messagebox.showerror("Error de Validación", f"Nombre: {mensaje}")
            return False
        
        # Validar apellido
        valido, mensaje = utils.validar_nombre(apellido)
        if not valido:
            messagebox.showerror("Error de Validación", f"Apellido: {mensaje}")
            return False
        
        # Validar documento
        valido, mensaje = utils.validar_documento(documento)
        if not valido:
            messagebox.showerror("Error de Validación", mensaje)
            return False
        
        return True
    
    def agregar_empleado(self):
        """Agrega un nuevo empleado."""
        if not self.validar_formulario():
            return
        
        codigo = self.codigo_var.get().strip().upper()
        nombre = self.nombre_var.get().strip()
        apellido = self.apellido_var.get().strip()
        documento = self.documento_var.get().strip()
        cargo = self.cargo_var.get().strip()
        
        exito, mensaje = self.db.agregar_empleado(nombre, apellido, documento, cargo, codigo)
        
        if exito:
            messagebox.showinfo("Éxito", mensaje)
            self.limpiar_formulario()
            self.cargar_empleados()
            if self.refresh_callback:
                self.refresh_callback()
        else:
            messagebox.showerror("Error", mensaje)
    
    def actualizar_empleado(self):
        """Actualiza un empleado existente."""
        if not self.empleado_seleccionado_id:
            messagebox.showwarning(
                "Advertencia",
                "Por favor, seleccione un empleado de la tabla"
            )
            return
        
        if not self.validar_formulario():
            return
        
        codigo = self.codigo_var.get().strip().upper()
        nombre = self.nombre_var.get().strip()
        apellido = self.apellido_var.get().strip()
        documento = self.documento_var.get().strip()
        cargo = self.cargo_var.get().strip()
        
        exito, mensaje = self.db.actualizar_empleado(
            self.empleado_seleccionado_id,
            nombre,
            apellido,
            documento,
            cargo,
            codigo
        )
        
        if exito:
            messagebox.showinfo("Éxito", mensaje)
            self.limpiar_formulario()
            self.cargar_empleados()
            if self.refresh_callback:
                self.refresh_callback()
        else:
            messagebox.showerror("Error", mensaje)
    
    def eliminar_empleado(self):
        """Elimina un empleado."""
        if not self.empleado_seleccionado_id:
            messagebox.showwarning(
                "Advertencia",
                "Por favor, seleccione un empleado de la tabla"
            )
            return
        
        # Confirmar
        respuesta = messagebox.askyesno(
            "Confirmar Eliminación",
            "¿Está seguro de que desea eliminar este empleado?\n"
            "Esta acción desactivará al empleado pero mantendrá sus registros."
        )
        
        if respuesta:
            exito, mensaje = self.db.eliminar_empleado(self.empleado_seleccionado_id)
            
            if exito:
                messagebox.showinfo("Éxito", mensaje)
                self.limpiar_formulario()
                self.cargar_empleados()
                if self.refresh_callback:
                    self.refresh_callback()
            else:
                messagebox.showerror("Error", mensaje)
    
    def refresh(self):
        """Refresca el panel."""
        self.cargar_empleados()
