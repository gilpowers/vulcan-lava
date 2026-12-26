@echo off
rem -- Lanza cualquier script de Python --
rem Verifica la instalación de Python y ejecuta launcher.py

echo Verificando la instalacion de Python...

rem Verifica si Python esta en el PATH
where python >nul 2>nul
if %errorlevel%==0 (
    echo.
    echo Python ya esta instalado.
    python --version
    goto :lanzar_python_script
)

rem Si no esta, lo instala
echo.
echo Python NO esta instalado. Procediendo a instalar Python 3.13.7...
winget install Python.Python.3.13 --source winget
if %errorlevel%==0 (
    echo.
    echo Instalacion de Python 3.13.7 completada con exito.
    timeout /t 5 >nul
    goto :lanzar_python_script
) else (
    echo.
    echo La instalacion de Python fallo. Por favor, verifique el error manualmente.
    goto :fin
)

:lanzar_python_script
echo.
echo =========================================
echo Python listo. Ejecutando el lanzador...
echo =========================================
echo.

rem Lanza el script de python principal desde su propia carpeta
cd /d "%~dp0"
python launcher.py

:fin
echo.
echo Proceso finalizado.
pause
