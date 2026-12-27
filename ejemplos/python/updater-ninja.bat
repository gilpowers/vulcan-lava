@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

REM ============================================================================
REM  updater-ninja.bat
REM  Ejecuta nuevo_sol.py --ninja usando un Python 3.7+ (el codigo usa
REM  dataclasses y f-strings). Vulcan puede traer en su PATH un Python antiguo,
REM  por eso se prueban varios candidatos y se valida la version.
REM  Uso:  updater-ninja.bat [--modelo NOMBRE]
REM  Variable opcional: NUEVO_SOL_NOPAUSE=1 (omite el pause final)
REM ============================================================================

set "PYEXE="

REM 1) Launcher oficial de Windows (py -3)
where py >nul 2>nul
if !errorlevel! equ 0 (
    py -3 -c "import sys; sys.exit(0 if sys.version_info>=(3,7) else 1)" >nul 2>nul
    if !errorlevel! equ 0 set "PYEXE=py -3"
)

REM 2) Instalaciones tipicas por usuario / sistema
if not defined PYEXE (
    for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*" "%ProgramFiles%\Python3*" "%ProgramFiles(x86)%\Python3*") do (
        if not defined PYEXE if exist "%%~D\python.exe" (
            "%%~D\python.exe" -c "import sys; sys.exit(0 if sys.version_info>=(3,7) else 1)" >nul 2>nul
            if !errorlevel! equ 0 set "PYEXE="%%~D\python.exe""
        )
    )
)

REM 3) python del PATH (solo si es 3.7+)
if not defined PYEXE (
    where python >nul 2>nul
    if !errorlevel! equ 0 (
        python -c "import sys; sys.exit(0 if sys.version_info>=(3,7) else 1)" >nul 2>nul
        if !errorlevel! equ 0 set "PYEXE=python"
    )
)

if not defined PYEXE (
    echo [ERROR] No se encontro Python 3.7 o superior.
    echo Version detectada en PATH:
    python --version 2>&1
    echo.
    echo Instale Python 3.13 con:  winget install Python.Python.3.13 --source winget
    choice /M "Desea instalar Python 3.13 ahora con winget"
    if !errorlevel! equ 1 (
        winget install Python.Python.3.13 --source winget
        echo.
        echo Cuando termine la instalacion, vuelva a ejecutar la opcion 6 del menu.
    )
    if not defined NUEVO_SOL_NOPAUSE pause
    exit /b 1
)

echo Usando: %PYEXE%
%PYEXE% nuevo_sol.py --ninja %*
set "RC=%errorlevel%"

if not defined NUEVO_SOL_NOPAUSE pause
exit /b %RC%
