"""
Funciones de utilidad para la aplicación.
"""

from datetime import datetime
from typing import List, Tuple
import csv
import config


def formatear_fecha_hora(fecha_hora_str: str, formato_salida: str = None) -> str:
    """
    Formatea una fecha/hora de la base de datos a formato legible.
    
    Args:
        fecha_hora_str: Fecha/hora en formato de base de datos
        formato_salida: Formato deseado (por defecto DISPLAY_DATETIME_FORMAT)
        
    Returns:
        Fecha/hora formateada
    """
    if not fecha_hora_str:
        return ""
    
    try:
        # Intentar parsear desde formato de base de datos
        dt = datetime.strptime(fecha_hora_str, config.DATETIME_FORMAT)
    except ValueError:
        try:
            # Intentar formato ISO
            dt = datetime.fromisoformat(fecha_hora_str)
        except ValueError:
            return fecha_hora_str
    
    formato = formato_salida or config.DISPLAY_DATETIME_FORMAT
    return dt.strftime(formato)


def formatear_fecha(fecha_str: str) -> str:
    """
    Formatea una fecha a formato legible.
    
    Args:
        fecha_str: Fecha en formato YYYY-MM-DD
        
    Returns:
        Fecha formateada DD/MM/YYYY
    """
    if not fecha_str:
        return ""
    
    try:
        dt = datetime.strptime(fecha_str, config.DATE_FORMAT)
        return dt.strftime(config.DISPLAY_DATE_FORMAT)
    except ValueError:
        return fecha_str


def obtener_fecha_actual() -> str:
    """Retorna la fecha actual en formato YYYY-MM-DD."""
    return datetime.now().strftime(config.DATE_FORMAT)


def obtener_hora_actual() -> str:
    """Retorna la hora actual en formato HH:MM:SS."""
    return datetime.now().strftime(config.TIME_FORMAT)


def obtener_fecha_hora_actual() -> str:
    """Retorna la fecha y hora actual en formato legible."""
    return datetime.now().strftime(config.DISPLAY_DATETIME_FORMAT)


def validar_nombre(nombre: str) -> Tuple[bool, str]:
    """
    Valida un nombre.
    
    Args:
        nombre: Nombre a validar
        
    Returns:
        Tupla (válido, mensaje_error)
    """
    nombre = nombre.strip()
    
    if not nombre:
        return False, "El nombre no puede estar vacío"
    
    if len(nombre) < config.MIN_NOMBRE_LENGTH:
        return False, f"El nombre debe tener al menos {config.MIN_NOMBRE_LENGTH} caracteres"
    
    if len(nombre) > config.MAX_NOMBRE_LENGTH:
        return False, f"El nombre no puede exceder {config.MAX_NOMBRE_LENGTH} caracteres"
    
    if not nombre.replace(" ", "").isalpha():
        return False, "El nombre solo puede contener letras"
    
    return True, ""


def validar_documento(documento: str) -> Tuple[bool, str]:
    """
    Valida un número de documento.
    
    Args:
        documento: Documento a validar
        
    Returns:
        Tupla (válido, mensaje_error)
    """
    documento = documento.strip()
    
    if not documento:
        return False, "El documento no puede estar vacío"
    
    if len(documento) < config.MIN_DOCUMENTO_LENGTH:
        return False, f"El documento debe tener al menos {config.MIN_DOCUMENTO_LENGTH} caracteres"
    
    if len(documento) > config.MAX_DOCUMENTO_LENGTH:
        return False, f"El documento no puede exceder {config.MAX_DOCUMENTO_LENGTH} caracteres"
    
    return True, ""


def validar_codigo(codigo: str) -> Tuple[bool, str]:
    """
    Valida un código de empleado.
    
    Args:
        codigo: Código a validar
        
    Returns:
        Tupla (válido, mensaje_error)
    """
    codigo = codigo.strip().upper()
    
    if not codigo:
        return False, "El código no puede estar vacío"
    
    if len(codigo) < config.MIN_CODIGO_LENGTH:
        return False, f"El código debe tener al menos {config.MIN_CODIGO_LENGTH} caracteres"
    
    if len(codigo) > config.MAX_CODIGO_LENGTH:
        return False, f"El código no puede exceder {config.MAX_CODIGO_LENGTH} caracteres"
    
    # Permitir solo alfanuméricos (sin espacios ni caracteres especiales)
    if not codigo.isalnum():
        return False, "El código solo puede contener letras y números"
    
    return True, ""


def calcular_horas_trabajadas(registros: List[dict]) -> dict:
    """
    Calcula las horas trabajadas a partir de registros de entrada/salida.
    
    Args:
        registros: Lista de registros ordenados por fecha_hora
        
    Returns:
        Diccionario con estadísticas de horas trabajadas
    """
    total_segundos = 0
    dias_trabajados = set()
    entradas_sin_salida = 0
    
    entrada_actual = None
    
    for registro in registros:
        fecha_hora = datetime.fromisoformat(registro['fecha_hora'])
        fecha = fecha_hora.date()
        
        if registro['tipo'] == 'entrada':
            entrada_actual = fecha_hora
            dias_trabajados.add(fecha)
        elif registro['tipo'] == 'salida' and entrada_actual:
            # Calcular diferencia
            diferencia = fecha_hora - entrada_actual
            total_segundos += diferencia.total_seconds()
            entrada_actual = None
    
    # Si hay una entrada sin salida
    if entrada_actual:
        entradas_sin_salida = 1
    
    # Convertir segundos a horas, minutos
    total_horas = int(total_segundos // 3600)
    total_minutos = int((total_segundos % 3600) // 60)
    
    return {
        'total_horas': total_horas,
        'total_minutos': total_minutos,
        'dias_trabajados': len(dias_trabajados),
        'entradas_sin_salida': entradas_sin_salida,
        'total_segundos': total_segundos
    }


def exportar_a_csv(registros: List[dict], archivo: str) -> Tuple[bool, str]:
    """
    Exporta registros a un archivo CSV.
    
    Args:
        registros: Lista de registros
        archivo: Ruta del archivo CSV
        
    Returns:
        Tupla (éxito, mensaje)
    """
    if not registros:
        return False, "No hay registros para exportar"
    
    try:
        with open(archivo, 'w', newline='', encoding='utf-8') as f:
            # Obtener las columnas del primer registro
            columnas = list(registros[0].keys())
            
            writer = csv.DictWriter(f, fieldnames=columnas)
            writer.writeheader()
            
            # Escribir registros formateando fechas
            for registro in registros:
                registro_formateado = registro.copy()
                if 'fecha_hora' in registro_formateado:
                    registro_formateado['fecha_hora'] = formatear_fecha_hora(
                        registro_formateado['fecha_hora']
                    )
                writer.writerow(registro_formateado)
        
        return True, f"Registros exportados exitosamente a {archivo}"
    except Exception as e:
        return False, f"Error al exportar: {str(e)}"


def centrar_ventana(ventana, ancho: int, alto: int):
    """
    Centra una ventana en la pantalla.
    
    Args:
        ventana: Ventana de Tkinter
        ancho: Ancho de la ventana
        alto: Alto de la ventana
    """
    # Obtener dimensiones de la pantalla
    ancho_pantalla = ventana.winfo_screenwidth()
    alto_pantalla = ventana.winfo_screenheight()
    
    # Calcular posición
    x = (ancho_pantalla - ancho) // 2
    y = (alto_pantalla - alto) // 2
    
    # Establecer geometría
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
