@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

REM ============================================================================
REM compilar_gpan.bat - Compilador local de paneles GPAN (SIN actualizar de red)
REM
REM Que hace:
REM   1) Busca pc.exe de Maptek Vulcan 11 (oficial) o Vulcan 12+.
REM   2) Compila todos los archivos *.gpan dentro de scripts\ayudante.data\
REM      generando sus *.cgp correspondientes.
REM   3) NO descarga nada desde GitHub ni modifica scripts .lava / config / logs.
REM ============================================================================

set "SCRIPT_DIR=%~dp0"
set "DATA_DIR=%SCRIPT_DIR%ayudante.data"

echo ============================================================================
echo  SuperSeba - Compilador local GPAN ^(sin red^)
echo ============================================================================
echo  Carpeta GPAN: %DATA_DIR%
echo.

if not exist "%DATA_DIR%" (
    echo [ERROR] No se encontro la carpeta: %DATA_DIR%
    goto :fail
)

set "PC_EXE="

if defined VULCAN_EXE (
    if exist "%VULCAN_EXE%\pc.exe" set "PC_EXE=%VULCAN_EXE%\pc.exe"
)
if not defined PC_EXE (
    for /d %%V in ("C:\Program Files\Maptek\Vulcan 11*") do (
        if not defined PC_EXE if exist "%%~fV\bin\exe\pc.exe" set "PC_EXE=%%~fV\bin\exe\pc.exe"
    )
)
if not defined PC_EXE (
    for /d %%V in ("C:\Program Files\Maptek\Vulcan*") do (
        if not defined PC_EXE if exist "%%~fV\bin\exe\pc.exe" set "PC_EXE=%%~fV\bin\exe\pc.exe"
    )
)
if not defined PC_EXE (
    for /f "delims=" %%P in ('where pc.exe 2^>nul') do (
        if not defined PC_EXE set "PC_EXE=%%P"
    )
)

if not defined PC_EXE (
    echo [ERROR] No se encontro pc.exe de Maptek Vulcan.
    echo         Verifique que Vulcan este instalado o defina VULCAN_EXE.
    goto :fail
)

echo  Compilador: %PC_EXE%
echo.

set "COUNT=0"
pushd "%DATA_DIR%"
for %%F in ("*.gpan") do (
    set /a COUNT+=1
    echo  Compilando: %%~nxF
    "%PC_EXE%" "%%~nxF"
    if errorlevel 1 (
        popd
        echo.
        echo [ERROR] Fallo la compilacion de %%~nxF
        goto :fail
    )
    if exist "%%~nF.cgp" echo  [OK] Generado: %%~nF.cgp
)
popd

if "%COUNT%"=="0" (
    echo [AVISO] No se encontraron archivos *.gpan en %DATA_DIR%
    goto :fail
)

echo.
echo ============================================================================
echo  [OK] %COUNT% archivo^(s^) GPAN compilado^(s^) correctamente.
echo ============================================================================
echo.
pause
exit /b 0

:fail
echo.
pause
exit /b 1
