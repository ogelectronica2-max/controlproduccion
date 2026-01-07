@echo off
chcp 65001 > nul
title Sistema de Control de Producción - Empresa de Papel
color 0F

echo ================================================
echo     SISTEMA DE CONTROL DE PRODUCCIÓN
echo         EMPRESA DE PAPEL
echo ================================================
echo.

REM Verificar si estamos en la carpeta correcta
if not exist "main.py" (
    echo ERROR: No se encuentra main.py
    echo Asegúrese de ejecutar este archivo desde la carpeta del proyecto
    echo.
    pause
    exit /b 1
)

echo [1/5] Verificando entorno virtual...

REM Verificar si existe el entorno virtual
if not exist "venv\Scripts\python.exe" (
    echo   - No se encontró entorno virtual. Creando uno nuevo...
    python -m venv venv
    
    if errorlevel 1 (
        echo ERROR: No se pudo crear el entorno virtual
        echo Asegúrese de tener Python instalado correctamente
        echo.
        pause
        exit /b 1
    )
    
    echo   - Entorno virtual creado exitosamente.
) else (
    echo   - Entorno virtual encontrado.
)

echo [2/5] Activando entorno virtual...
call venv\Scripts\activate.bat

if errorlevel 1 (
    echo ERROR: No se pudo activar el entorno virtual
    echo.
    pause
    exit /b 1
)

echo [3/5] Verificando e instalando dependencias...

REM Verificar si existe requirements.txt
if exist "requirements.txt" (
    echo   - Instalando/actualizando dependencias desde requirements.txt...
    pip install -r requirements.txt --upgrade
) else (
    echo   - No se encontró requirements.txt, instalando dependencias básicas...
    
    REM Instalar las dependencias principales una por una
    pip install customtkinter==5.2.0
    pip install Pillow==10.1.0
    pip install python-barcode==0.14.0
    pip install reportlab==4.0.4
    pip install pandas==2.1.3
    pip install openpyxl==3.1.2
    pip install qrcode[pil]==7.4.2
    pip install matplotlib==3.8.2
    pip install python-dotenv==1.0.0
    pip install packaging==23.2
    pip install setuptools==68.2.2
)

if errorlevel 1 (
    echo ADVERTENCIA: Hubo problemas instalando algunas dependencias.
    echo Intentando continuar de todos modos...
)

echo [4/5] Verificando estructura del proyecto...

REM Crear carpetas necesarias si no existen
if not exist "data" mkdir data
if not exist "config" mkdir config
if not exist "logs" mkdir logs
if not exist "barcodes" mkdir barcodes
if not exist "exports" mkdir exports
if not exist "temp" mkdir temp

echo   - Estructura de carpetas verificada.

echo [5/5] Iniciando el sistema...
echo ================================================
echo.

REM Ejecutar el sistema
python main.py

REM Verificar si hubo error al ejecutar
if errorlevel 1 (
    echo.
    echo ================================================
    echo ERROR: El sistema se cerró inesperadamente
    echo.
    echo Posibles soluciones:
    echo 1. Verifique que todas las dependencias estén instaladas
    echo 2. Revise los archivos de configuración
    echo 3. Ejecute el sistema manualmente para ver el error
    echo ================================================
    echo.
)

REM Mantener la ventana abierta para ver errores
echo.
echo ================================================
echo El sistema ha finalizado.
echo Presione cualquier tecla para cerrar esta ventana...
pause > nul