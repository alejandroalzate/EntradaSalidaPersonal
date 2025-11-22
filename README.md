# Sistema de Control de Entrada y Salida del Personal

Aplicación de escritorio para Windows que permite gestionar el registro de entrada y salida del personal, administrar empleados y generar reportes de asistencia.

## Características

- ✅ **Registro de Entrada/Salida**: Interfaz simple con botones grandes para marcar entrada y salida
- 👥 **Gestión de Empleados**: CRUD completo (Crear, Leer, Actualizar, Eliminar)
- 📊 **Reportes**: Generación de reportes con filtros por fecha y empleado
- 💾 **Base de Datos Local**: SQLite, sin necesidad de servidor
- 🎨 **Interfaz Minimalista**: Diseño limpio y fácil de usar
- 📁 **Exportación**: Exportar reportes a CSV

## Requisitos

- Python 3.7 o superior
- Tkinter (incluido con Python)
- SQLite3 (incluido con Python)

## Instalación

### Opción 1: Ejecutar con Python

1. Asegúrese de tener Python instalado:
```bash
python --version
```

2. Clone o descargue este repositorio

3. Ejecute la aplicación:
```bash
python main.py
```

### Opción 2: Crear Ejecutable para Windows

Para crear un archivo `.exe` que no requiera Python instalado:

1. Instale PyInstaller:
```bash
pip install pyinstaller
```

2. Cree el ejecutable:
```bash
pyinstaller --onefile --windowed --name "SistemaAsistencia" main.py
```

3. El ejecutable se creará en la carpeta `dist/`

## Uso

### 1. Gestión de Empleados

Antes de registrar asistencia, debe agregar empleados:

1. Vaya a la pestaña **"👥 Empleados"**
2. Complete el formulario con los datos del empleado:
   - Nombre (obligatorio)
   - Apellido (obligatorio)
   - Documento (obligatorio, único)
   - Cargo (opcional)
3. Haga clic en **"➕ Agregar"**

Para editar o eliminar:
- Seleccione un empleado de la tabla
- Los datos se cargarán en el formulario
- Modifique y haga clic en **"✏️ Actualizar"** o **"🗑️ Eliminar"**

### 2. Registro de Entrada/Salida

1. Vaya a la pestaña **"📋 Registro"**
2. Seleccione el empleado del menú desplegable
3. El sistema mostrará el estado actual (DENTRO/FUERA)
4. Haga clic en **"✓ ENTRADA"** o **"✗ SALIDA"** según corresponda
5. El sistema validará que no se registre entrada si ya está dentro, o salida si está fuera

### 3. Reportes

1. Vaya a la pestaña **"📊 Reportes"**
2. Seleccione el rango de fechas:
   - Use los botones rápidos: **Hoy**, **Esta Semana**, **Este Mes**
   - O ingrese fechas manualmente en formato `YYYY-MM-DD`
3. Seleccione un empleado específico o **"Todos los empleados"**
4. Haga clic en **"🔍 Buscar"**
5. El sistema mostrará:
   - Tabla con todos los registros
   - Estadísticas: total de registros, entradas, salidas, días trabajados, horas totales
6. Para exportar, haga clic en **"📄 Exportar a CSV"**

## Estructura del Proyecto

```
EntradaSalidaPersonal/
├── main.py              # Aplicación principal
├── database.py          # Gestión de base de datos SQLite
├── config.py            # Configuración de la aplicación
├── utils.py             # Funciones de utilidad
├── ui_registro.py       # Panel de registro de entrada/salida
├── ui_empleados.py      # Panel de gestión de empleados
├── ui_reportes.py       # Panel de reportes
├── asistencia.db        # Base de datos (se crea automáticamente)
└── README.md            # Este archivo
```

## Base de Datos

La aplicación crea automáticamente una base de datos SQLite (`asistencia.db`) con las siguientes tablas:

### Tabla: empleados
- `id`: ID único
- `nombre`: Nombre del empleado
- `apellido`: Apellido del empleado
- `documento`: Número de documento (único)
- `cargo`: Cargo del empleado
- `activo`: Estado (1=activo, 0=inactivo)
- `fecha_creacion`: Fecha de creación del registro

### Tabla: registros
- `id`: ID único
- `empleado_id`: Referencia al empleado
- `tipo`: 'entrada' o 'salida'
- `fecha_hora`: Fecha y hora del registro

## Notas Importantes

- **Eliminación de Empleados**: La eliminación es "suave" (soft delete), el empleado se marca como inactivo pero sus registros se mantienen
- **Validación de Registros**: No se puede registrar entrada si el empleado ya está dentro, ni salida si está fuera
- **Formato de Fechas**: 
  - Base de datos: `YYYY-MM-DD HH:MM:SS`
  - Visualización: `DD/MM/YYYY HH:MM:SS`
- **Cálculo de Horas**: Se calculan automáticamente basándose en pares entrada-salida

## Solución de Problemas

### La aplicación no inicia
- Verifique que Python esté instalado correctamente
- Asegúrese de que Tkinter esté disponible (viene con Python en Windows)

### Error de base de datos
- Verifique que tenga permisos de escritura en la carpeta de la aplicación
- Si el archivo `asistencia.db` está corrupto, elimínelo y se creará uno nuevo

### Los empleados no aparecen en el selector
- Verifique que haya agregado empleados en la pestaña "Empleados"
- Asegúrese de que los empleados estén activos (no eliminados)

## Licencia

Este proyecto es de código abierto y está disponible para uso personal y comercial.

## Soporte

Para reportar problemas o sugerencias, por favor contacte al desarrollador.
