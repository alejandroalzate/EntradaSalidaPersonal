"""
Configuración general de la aplicación.
"""

import os

# ==================== RUTAS ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "asistencia.db")

# ==================== CONFIGURACIÓN DE UI ====================
# Ventana principal
WINDOW_TITLE = "Sistema de Control de Asistencia"
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700

# Colores (tema minimalista)
COLOR_PRIMARY = "#2563eb"      # Azul
COLOR_SUCCESS = "#16a34a"      # Verde
COLOR_DANGER = "#dc2626"       # Rojo
COLOR_WARNING = "#ea580c"      # Naranja
COLOR_BACKGROUND = "#f8fafc"   # Gris muy claro
COLOR_TEXT = "#1e293b"         # Gris oscuro
COLOR_BORDER = "#e2e8f0"       # Gris claro

# Botones
BUTTON_ENTRADA_BG = COLOR_SUCCESS
BUTTON_SALIDA_BG = COLOR_DANGER
BUTTON_PRIMARY_BG = COLOR_PRIMARY

# ==================== FORMATO DE FECHA/HORA ====================
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M:%S"
DISPLAY_DATETIME_FORMAT = "%d/%m/%Y %H:%M:%S"
DISPLAY_DATE_FORMAT = "%d/%m/%Y"
DISPLAY_TIME_FORMAT = "%H:%M:%S"

# ==================== MENSAJES ====================
MSG_EMPLEADO_AGREGADO = "Empleado agregado exitosamente"
MSG_EMPLEADO_ACTUALIZADO = "Empleado actualizado exitosamente"
MSG_EMPLEADO_ELIMINADO = "Empleado eliminado exitosamente"
MSG_ENTRADA_REGISTRADA = "Entrada registrada exitosamente"
MSG_SALIDA_REGISTRADA = "Salida registrada exitosamente"
MSG_ERROR_SELECCIONAR_EMPLEADO = "Por favor, seleccione un empleado"
MSG_ERROR_CAMPOS_VACIOS = "Por favor, complete todos los campos obligatorios"
MSG_ERROR_DOCUMENTO_DUPLICADO = "Ya existe un empleado con ese documento"

# ==================== VALIDACIÓN ====================
MIN_NOMBRE_LENGTH = 2
MIN_DOCUMENTO_LENGTH = 5
MAX_NOMBRE_LENGTH = 50
MAX_DOCUMENTO_LENGTH = 20
MAX_CARGO_LENGTH = 50

# Validación de código
MIN_CODIGO_LENGTH = 3
MAX_CODIGO_LENGTH = 15
