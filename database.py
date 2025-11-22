"""
Módulo de gestión de base de datos SQLite para el sistema de control de asistencia.
Maneja empleados y registros de entrada/salida.
"""

import sqlite3
from datetime import datetime
from typing import List, Tuple, Optional
import os


class Database:
    """Clase para gestionar la base de datos de asistencia."""
    
    def __init__(self, db_path: str = "asistencia.db"):
        """
        Inicializa la conexión a la base de datos.
        
        Args:
            db_path: Ruta al archivo de base de datos
        """
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self) -> sqlite3.Connection:
        """Crea y retorna una conexión a la base de datos."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Permite acceder a columnas por nombre
        return conn
    
    def init_database(self):
        """Crea las tablas si no existen."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Tabla de empleados
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS empleados (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE NOT NULL,
                nombre TEXT NOT NULL,
                apellido TEXT NOT NULL,
                documento TEXT UNIQUE NOT NULL,
                cargo TEXT,
                activo INTEGER DEFAULT 1,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Tabla de registros de entrada/salida
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS registros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                empleado_id INTEGER NOT NULL,
                tipo TEXT NOT NULL CHECK(tipo IN ('entrada', 'salida')),
                fecha_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (empleado_id) REFERENCES empleados(id)
            )
        """)
        
        # Índices para mejorar rendimiento
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_registros_empleado 
            ON registros(empleado_id)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_registros_fecha 
            ON registros(fecha_hora)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_empleados_codigo 
            ON empleados(codigo)
        """)
        
        # Migración: agregar columna codigo si no existe
        self._migrate_add_codigo_column(cursor)
        
        conn.commit()
        conn.close()
    
    def _migrate_add_codigo_column(self, cursor):
        """Migración: agrega columna codigo si no existe en tabla empleados."""
        try:
            # Verificar si la columna codigo ya existe
            cursor.execute("PRAGMA table_info(empleados)")
            columns = [column[1] for column in cursor.fetchall()]
            
            if 'codigo' not in columns:
                # Agregar columna codigo (permitir NULL temporalmente)
                cursor.execute("""
                    ALTER TABLE empleados 
                    ADD COLUMN codigo TEXT
                """)
                
                # Generar códigos para empleados existentes
                cursor.execute("SELECT id FROM empleados WHERE codigo IS NULL")
                empleados_sin_codigo = cursor.fetchall()
                
                for idx, row in enumerate(empleados_sin_codigo, start=1):
                    codigo = f"EMP{idx:04d}"  # EMP0001, EMP0002, etc.
                    cursor.execute("""
                        UPDATE empleados 
                        SET codigo = ? 
                        WHERE id = ?
                    """, (codigo, row[0]))
        except Exception as e:
            # Si hay error en la migración, continuar (tabla nueva)
            pass
    
    # ==================== GESTIÓN DE EMPLEADOS ====================
    
    def agregar_empleado(self, nombre: str, apellido: str, documento: str, 
                        cargo: str = "", codigo: str = "") -> Tuple[bool, str]:
        """
        Agrega un nuevo empleado a la base de datos.
        
        Args:
            nombre: Nombre del empleado
            apellido: Apellido del empleado
            documento: Número de documento (único)
            cargo: Cargo del empleado
            codigo: Código único del empleado
            
        Returns:
            Tupla (éxito, mensaje)
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO empleados (codigo, nombre, apellido, documento, cargo)
                VALUES (?, ?, ?, ?, ?)
            """, (codigo.strip(), nombre.strip(), apellido.strip(), documento.strip(), cargo.strip()))
            
            conn.commit()
            conn.close()
            return True, "Empleado agregado exitosamente"
        except sqlite3.IntegrityError as e:
            error_msg = str(e).lower()
            if 'codigo' in error_msg:
                return False, "Ya existe un empleado con ese código"
            elif 'documento' in error_msg:
                return False, "Ya existe un empleado con ese documento"
            else:
                return False, "Error: dato duplicado"
        except Exception as e:
            return False, f"Error al agregar empleado: {str(e)}"
    
    def obtener_empleados(self, solo_activos: bool = True) -> List[dict]:
        """
        Obtiene la lista de empleados.
        
        Args:
            solo_activos: Si True, solo retorna empleados activos
            
        Returns:
            Lista de diccionarios con datos de empleados
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if solo_activos:
            cursor.execute("""
                SELECT id, codigo, nombre, apellido, documento, cargo, activo, fecha_creacion
                FROM empleados
                WHERE activo = 1
                ORDER BY apellido, nombre
            """)
        else:
            cursor.execute("""
                SELECT id, codigo, nombre, apellido, documento, cargo, activo, fecha_creacion
                FROM empleados
                ORDER BY apellido, nombre
            """)
        
        empleados = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return empleados
    
    def obtener_empleado_por_id(self, empleado_id: int) -> Optional[dict]:
        """
        Obtiene un empleado por su ID.
        
        Args:
            empleado_id: ID del empleado
            
        Returns:
            Diccionario con datos del empleado o None
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, codigo, nombre, apellido, documento, cargo, activo, fecha_creacion
            FROM empleados
            WHERE id = ?
        """, (empleado_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    def actualizar_empleado(self, empleado_id: int, nombre: str, apellido: str, 
                           documento: str, cargo: str = "", codigo: str = "") -> Tuple[bool, str]:
        """
        Actualiza los datos de un empleado.
        
        Args:
            empleado_id: ID del empleado
            nombre: Nuevo nombre
            apellido: Nuevo apellido
            documento: Nuevo documento
            cargo: Nuevo cargo
            codigo: Nuevo código
            
        Returns:
            Tupla (éxito, mensaje)
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE empleados
                SET codigo = ?, nombre = ?, apellido = ?, documento = ?, cargo = ?
                WHERE id = ?
            """, (codigo.strip(), nombre.strip(), apellido.strip(), documento.strip(), 
                  cargo.strip(), empleado_id))
            
            conn.commit()
            conn.close()
            
            if cursor.rowcount > 0:
                return True, "Empleado actualizado exitosamente"
            else:
                return False, "Empleado no encontrado"
        except sqlite3.IntegrityError as e:
            error_msg = str(e).lower()
            if 'codigo' in error_msg:
                return False, "Ya existe un empleado con ese código"
            elif 'documento' in error_msg:
                return False, "Ya existe un empleado con ese documento"
            else:
                return False, "Error: dato duplicado"
        except Exception as e:
            return False, f"Error al actualizar empleado: {str(e)}"
    
    def eliminar_empleado(self, empleado_id: int) -> Tuple[bool, str]:
        """
        Desactiva un empleado (soft delete).
        
        Args:
            empleado_id: ID del empleado
            
        Returns:
            Tupla (éxito, mensaje)
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE empleados
                SET activo = 0
                WHERE id = ?
            """, (empleado_id,))
            
            conn.commit()
            conn.close()
            
            if cursor.rowcount > 0:
                return True, "Empleado desactivado exitosamente"
            else:
                return False, "Empleado no encontrado"
        except Exception as e:
            return False, f"Error al eliminar empleado: {str(e)}"
    
    def obtener_empleado_por_codigo(self, codigo: str) -> Optional[dict]:
        """
        Obtiene un empleado por su código.
        
        Args:
            codigo: Código del empleado
            
        Returns:
            Diccionario con datos del empleado o None
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, codigo, nombre, apellido, documento, cargo, activo, fecha_creacion
            FROM empleados
            WHERE codigo = ? AND activo = 1
        """, (codigo.strip().upper(),))
        
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    # ==================== GESTIÓN DE REGISTROS ====================
    
    def registrar_entrada_salida(self, empleado_id: int, 
                                tipo: str) -> Tuple[bool, str]:
        """
        Registra una entrada o salida de un empleado.
        
        Args:
            empleado_id: ID del empleado
            tipo: 'entrada' o 'salida'
            
        Returns:
            Tupla (éxito, mensaje)
        """
        if tipo not in ['entrada', 'salida']:
            return False, "Tipo debe ser 'entrada' o 'salida'"
        
        # Verificar estado actual del empleado
        estado_actual = self.obtener_estado_empleado(empleado_id)
        
        if tipo == 'entrada' and estado_actual == 'dentro':
            return False, "El empleado ya registró su entrada"
        
        if tipo == 'salida' and estado_actual == 'fuera':
            return False, "El empleado no ha registrado entrada"
        
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO registros (empleado_id, tipo, fecha_hora)
                VALUES (?, ?, ?)
            """, (empleado_id, tipo, datetime.now()))
            
            conn.commit()
            conn.close()
            
            return True, f"{tipo.capitalize()} registrada exitosamente"
        except Exception as e:
            return False, f"Error al registrar {tipo}: {str(e)}"
    
    def obtener_estado_empleado(self, empleado_id: int) -> str:
        """
        Obtiene el estado actual de un empleado (dentro/fuera).
        
        Args:
            empleado_id: ID del empleado
            
        Returns:
            'dentro', 'fuera' o 'sin_registro'
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT tipo
            FROM registros
            WHERE empleado_id = ?
            ORDER BY fecha_hora DESC
            LIMIT 1
        """, (empleado_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return 'sin_registro'
        
        return 'dentro' if row['tipo'] == 'entrada' else 'fuera'
    
    def obtener_registros(self, fecha_inicio: Optional[str] = None,
                         fecha_fin: Optional[str] = None,
                         empleado_id: Optional[int] = None) -> List[dict]:
        """
        Obtiene registros con filtros opcionales.
        
        Args:
            fecha_inicio: Fecha inicio en formato 'YYYY-MM-DD'
            fecha_fin: Fecha fin en formato 'YYYY-MM-DD'
            empleado_id: ID del empleado (opcional)
            
        Returns:
            Lista de diccionarios con registros
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = """
            SELECT 
                r.id,
                r.empleado_id,
                e.nombre,
                e.apellido,
                e.documento,
                r.tipo,
                r.fecha_hora
            FROM registros r
            JOIN empleados e ON r.empleado_id = e.id
            WHERE 1=1
        """
        params = []
        
        if fecha_inicio:
            query += " AND DATE(r.fecha_hora) >= ?"
            params.append(fecha_inicio)
        
        if fecha_fin:
            query += " AND DATE(r.fecha_hora) <= ?"
            params.append(fecha_fin)
        
        if empleado_id:
            query += " AND r.empleado_id = ?"
            params.append(empleado_id)
        
        query += " ORDER BY r.fecha_hora DESC"
        
        cursor.execute(query, params)
        registros = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return registros
    
    def obtener_registros_hoy(self, limite: int = 10) -> List[dict]:
        """
        Obtiene los últimos registros del día actual.
        
        Args:
            limite: Número máximo de registros a retornar
            
        Returns:
            Lista de diccionarios con registros
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                r.id,
                r.empleado_id,
                e.nombre,
                e.apellido,
                r.tipo,
                r.fecha_hora
            FROM registros r
            JOIN empleados e ON r.empleado_id = e.id
            WHERE DATE(r.fecha_hora) = DATE('now')
            ORDER BY r.fecha_hora DESC
            LIMIT ?
        """, (limite,))
        
        registros = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return registros
