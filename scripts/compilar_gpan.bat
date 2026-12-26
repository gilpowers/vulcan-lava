@echo off
setlocal enabledelayedexpansion

REM ============================================================================
REM  compilar_gpan.bat (Producto - scripts/)
REM  Compila ayudante_paneles.gpan (u otros .gpan) a .cgp usando pc.exe de
REM  Maptek Vulcan.
REM  Ruta corroborada en ejemplos/lista (2).txt:
REM      C:\Program Files\Maptek\Vulcan 12.0.1\bin\exe\pc.exe
REM
REM  Uso:
REM    1) Doble clic: compila todos los .gpan en scripts\
REM    2) Arrastrar un .gpan encima de este .bat
REM    3) Consola: compilar_gpan.bat ayudante_paneles.gpan
REM ============================================================================

set "PC_EXE="

if defined VULCAN_EXE (
    if exist "%VULCAN_EXE%\pc.exe" (
        set "PC_EXE=%VULCAN_EXE%\pc.exe"
    )
)

if not defined PC_EXE (
    if exist "C:\Program Files\Maptek\Vulcan 12.0.1\bin\exe\pc.exe" (
        set "PC_EXE=C:\Program Files\Maptek\Vulcan 12.0.1\bin\exe\pc.exe"
    )
)

if not defined PC_EXE (
    where pc.exe >nul 2>&1
    if !errorlevel! equ 0 (
        set "PC_EXE=pc.exe"
    )
)

if not defined PC_EXE (
    echo [ERROR] No se encontro pc.exe.
    echo Abre este .bat desde el "Vulcan Command Prompt" ^(donde existe %%VULCAN_EXE%%^)
    echo o verifica la ruta de instalacion de Vulcan.
    echo.
    pause
    exit /b 1
)

echo Compilador detectado: %PC_EXE%
echo.

if not "%~1"=="" (
    call :compilar "%~1"
) else (
    set "ENCONTRADOS=0"
    for %%F in ("%~dp0*.gpan" "%~dp0data\*.gpan") do (
        if exist "%%~fF" (
            set "ENCONTRADOS=1"
            call :compilar "%%~fF"
        )
    )
    if "!ENCONTRADOS!"=="0" (
        echo [AVISO] No se encontraron archivos .gpan en: %~dp0 ni en %~dp0data\
    )
)

echo.
pause
exit /b 0

:compilar
set "GPAN_FILE=%~1"
if not exist "%GPAN_FILE%" (
    echo [ERROR] No existe el archivo: %GPAN_FILE%
    exit /b 1
)
echo Compilando: %GPAN_FILE%
pushd "%~dp1"
"%PC_EXE%" "%~nx1"
set "RC=%errorlevel%"
popd

if %RC% neq 0 (
    echo [ERROR] Fallo la compilacion ^(codigo %RC%^). Revisa la sintaxis de %~nx1.
) else (
    echo [OK] Generado: %~dpn1.cgp
)
echo.
exit /b %RC%
