@echo off
chcp 65001 > nul
echo ============================================
echo   SISTEMA DE CONTROL DE PRODUCCION
echo   (VERSION FINAL CORREGIDA)
echo ============================================
echo.

REM Navegar a la carpeta del script
cd /d "%~dp0"

echo [1/6] Verificando estructura de carpetas...
if not exist "src\ui" mkdir src\ui
if not exist "src\modules" mkdir src\modules
if not exist "src\database" mkdir src\database
if not exist "data" mkdir data
if not exist "config" mkdir config
if not exist "logs" mkdir logs

echo [2/6] Creando archivos necesarios...

REM Crear __init__.py necesarios
echo. > src\__init__.py
echo. > src\ui\__init__.py
echo. > src\modules\__init__.py
echo. > src\database\__init__.py

REM Crear config_manager.py básico si no existe
if not exist "src\modules\config_manager.py" (
    echo Creando config_manager.py básico...
    (
echo class ConfigManager:
echo     def __init__(self, config_file="config/settings.json"):
echo         self.settings = {
echo             'system': {
echo                 'company_name': 'Empresa de Papel S.A.',
echo                 'currency': '$',
echo                 'weight_unit': 'lb'
echo             }
echo         }
echo     
echo     def get_setting(self, section, key, default=None):
echo         return self.settings.get(section, {}).get(key, default)
    ) > "src\modules\config_manager.py"
)

REM Crear db_operations.py básico si no existe
if not exist "src\database\db_operations.py" (
    echo Creando db_operations.py básico...
    (
echo import sqlite3
echo from pathlib import Path
echo 
echo class DBOperations:
echo     def __init__(self, db_path="data/production.db"):
echo         self.db_path = Path(db_path)
echo     
echo     def initialize_database(self):
echo         try:
echo             self.db_path.parent.mkdir(parents=True, exist_ok=True)
echo             conn = sqlite3.connect(self.db_path)
echo             cursor = conn.cursor()
echo             
echo             cursor.execute('''
echo                 CREATE TABLE IF NOT EXISTS materia_prima (
echo                     id INTEGER PRIMARY KEY AUTOINCREMENT,
echo                     codigo_lote TEXT UNIQUE,
echo                     tipo_papel TEXT,
echo                     peso_inicial REAL,
echo                     peso_actual REAL,
echo                     estado TEXT DEFAULT 'disponible'
echo                 )
echo             ''')
echo             
echo             cursor.execute('''
echo                 CREATE TABLE IF NOT EXISTS operarios (
echo                     id INTEGER PRIMARY KEY AUTOINCREMENT,
echo                     codigo TEXT UNIQUE,
echo                     nombre TEXT,
echo                     activo INTEGER DEFAULT 1
echo                 )
echo             ''')
echo             
echo             cursor.execute('''
echo                 CREATE TABLE IF NOT EXISTS produccion (
echo                     id INTEGER PRIMARY KEY AUTOINCREMENT,
echo                     codigo_barras TEXT UNIQUE,
echo                     tipo_papel TEXT,
echo                     tipo_hilo TEXT,
echo                     peso REAL,
echo                     id_operario INTEGER,
echo                     fecha_produccion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
echo                 )
echo             ''')
echo             
echo             conn.commit()
echo             conn.close()
echo             print("Base de datos creada/verificada")
echo             return True
echo             
echo         except Exception as e:
echo             print(f"Error inicializando base de datos: {e}")
echo             return False
    ) > "src\database\db_operations.py"
)

echo [3/6] Verificando main_window.py...
REM Verificar si main_window.py necesita corrección
if exist "src\ui\main_window.py" (
    findstr /C:"def __init__(self, root, db, config)" "src\ui\main_window.py" > nul
    if errorlevel 1 (
        echo MainWindow no tiene parámetro config. Está bien.
    ) else (
        echo MainWindow requiere config. Se manejará en main.py
    )
)

echo [4/6] Configurando entorno virtual...
if not exist "venv\Scripts\python.exe" (
    echo   Creando entorno virtual...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: No se pudo crear el entorno virtual
        echo Verifique que Python esté instalado (python --version)
        pause
        exit /b 1
    )
)

echo [5/6] Activando entorno virtual e instalando dependencias...
call venv\Scripts\activate.bat

REM Instalar dependencias esenciales
echo Instalando CustomTkinter...
pip install customtkinter==5.2.0

echo Instalando Pillow...
pip install Pillow==10.1.0

echo [6/6] Iniciando sistema...
echo ============================================
echo.
python main.py

echo.
echo ============================================
echo Sistema finalizado
echo ============================================
pause