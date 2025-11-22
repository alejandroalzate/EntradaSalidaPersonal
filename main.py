"""
Sistema de Control de Asistencia del Personal
Aplicación de escritorio para gestionar entrada y salida de empleados.
"""

import tkinter as tk
from tkinter import ttk
import config
import utils
from database import Database
from ui_registro import RegistroPanel
from ui_empleados import EmpleadosPanel
from ui_reportes import ReportesPanel


class AplicacionAsistencia:
    """Aplicación principal del sistema de asistencia."""
    
    def __init__(self):
        """Inicializa la aplicación."""
        self.root = tk.Tk()
        self.root.title(config.WINDOW_TITLE)
        
        # Configurar ventana
        utils.centrar_ventana(
            self.root,
            config.WINDOW_WIDTH,
            config.WINDOW_HEIGHT
        )
        
        # Evitar redimensionar demasiado pequeño
        self.root.minsize(800, 600)
        
        # Inicializar base de datos
        self.db = Database(config.DB_PATH)
        
        # Crear interfaz
        self.crear_interfaz()
        
        # Configurar cierre de ventana
        self.root.protocol("WM_DELETE_WINDOW", self.cerrar_aplicacion)
    
    def crear_interfaz(self):
        """Crea la interfaz de usuario."""
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Crear Notebook (pestañas)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Crear paneles
        self.panel_registro = RegistroPanel(
            self.notebook,
            self.db,
            refresh_callback=self.refresh_otros_paneles
        )
        self.panel_empleados = EmpleadosPanel(
            self.notebook,
            self.db,
            refresh_callback=self.refresh_otros_paneles
        )
        self.panel_reportes = ReportesPanel(
            self.notebook,
            self.db
        )
        
        # Agregar pestañas
        self.notebook.add(self.panel_registro, text="📋 Registro")
        self.notebook.add(self.panel_empleados, text="👥 Empleados")
        self.notebook.add(self.panel_reportes, text="📊 Reportes")
        
        # Bind para cambio de pestaña
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)
        
        # Barra de estado
        self.crear_barra_estado()
        
        # Cargar datos iniciales
        self.cargar_datos_iniciales()
    
    def crear_barra_estado(self):
        """Crea la barra de estado en la parte inferior."""
        barra_frame = ttk.Frame(self.root, relief=tk.SUNKEN)
        barra_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.estado_label = ttk.Label(
            barra_frame,
            text="Sistema de Control de Asistencia - Listo",
            padding=(10, 5)
        )
        self.estado_label.pack(side=tk.LEFT)
        
        # Información de base de datos
        self.db_label = ttk.Label(
            barra_frame,
            text=f"BD: {config.DB_PATH}",
            padding=(10, 5)
        )
        self.db_label.pack(side=tk.RIGHT)
    
    def cargar_datos_iniciales(self):
        """Carga los datos iniciales en todos los paneles."""
        self.panel_registro.cargar_registros_hoy()
        self.panel_empleados.cargar_empleados()
        self.panel_reportes.cargar_empleados()
    
    def refresh_otros_paneles(self):
        """Refresca todos los paneles cuando hay cambios."""
        # Obtener pestaña actual
        tab_actual = self.notebook.index(self.notebook.select())
        
        # Refrescar todos los paneles
        self.panel_registro.refresh()
        self.panel_empleados.refresh()
        self.panel_reportes.refresh()
        
        # Actualizar estado
        self.estado_label.config(text="Datos actualizados")
        self.root.after(3000, lambda: self.estado_label.config(
            text="Sistema de Control de Asistencia - Listo"
        ))
    
    def on_tab_changed(self, event):
        """Maneja el cambio de pestaña."""
        tab_actual = self.notebook.index(self.notebook.select())
        
        # Refrescar panel actual
        if tab_actual == 0:  # Registro
            self.panel_registro.refresh()
        elif tab_actual == 1:  # Empleados
            self.panel_empleados.refresh()
        elif tab_actual == 2:  # Reportes
            self.panel_reportes.refresh()
    
    def cerrar_aplicacion(self):
        """Cierra la aplicación."""
        self.root.destroy()
    
    def ejecutar(self):
        """Ejecuta el loop principal de la aplicación."""
        self.root.mainloop()


def main():
    """Función principal."""
    app = AplicacionAsistencia()
    app.ejecutar()


if __name__ == "__main__":
    main()
