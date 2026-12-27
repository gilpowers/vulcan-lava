@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

REM ============================================================================
REM publicar.bat - Compila GPAN y empaqueta SuperSeba listo para distribucion
REM Uso: descomprimir el repo en local y hacer doble clic en publicar.bat
REM Salida:
REM   1) Compila scripts\ayudante.data\ayudante_paneles.gpan -> .cgp
REM   2) Genera SuperSeba_dist.zip (solo producto, sin config_rutas ni logs)
REM ============================================================================

set "SCRIPT_DIR=%~dp0"
set "DATA_DIR=%SCRIPT_DIR%ayudante.data"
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
    echo [ERROR] No se encontro el compilador GPAN ^(pc.exe^).
    echo Instale Maptek Vulcan 11 ^(o 12^) o verifique %%VULCAN_EXE%%.
    pause
    exit /b 1
)

echo ============================================================================
echo  SuperSeba - Compilacion GPAN y Empaquetado de Distribucion
echo ============================================================================
echo Compilador detectado: %PC_EXE%
echo.

for %%F in ("%DATA_DIR%\*.gpan") do (
    echo [1/2] Compilando: %%~nxF
    "%PC_EXE%" "%%~fF"
    if errorlevel 1 (
        echo [ERROR] Fallo al compilar %%~nxF
        pause
        exit /b 1
    )
    if exist "%DATA_DIR%\%%~nF.cgp" (
        echo [OK] Generado: %DATA_DIR%\%%~nF.cgp
    )
)

echo.
echo [2/2] Empaquetando producto limpio ^(sin config_rutas.txt, logs ni inventarios^)...
set "STAGE=%TEMP%\SuperSeba_stage_%RANDOM%"
set "ZIP_OUT=%SCRIPT_DIR%SuperSeba_dist.zip"

if exist "%STAGE%" rmdir /s /q "%STAGE%"
mkdir "%STAGE%\ayudante.data" >nul

copy /y "%SCRIPT_DIR%ayudante.lava" "%STAGE%\" >nul
copy /y "%DATA_DIR%\*.lava" "%STAGE%\ayudante.data\" >nul
copy /y "%DATA_DIR%\*.cgp"  "%STAGE%\ayudante.data\" >nul
if exist "%DATA_DIR%\calendario_eventos.csv" copy /y "%DATA_DIR%\calendario_eventos.csv" "%STAGE%\ayudante.data\" >nul

if exist "%ZIP_OUT%" del /f /q "%ZIP_OUT%"
powershell -NoProfile -Command "$ProgressPreference='SilentlyContinue'; Compress-Archive -Path '%STAGE%\*' -DestinationPath '%ZIP_OUT%' -Force"
if errorlevel 1 (
    echo [ERROR] No se pudo crear el archivo ZIP de distribucion.
    rmdir /s /q "%STAGE%" >nul 2>&1
    pause
    exit /b 1
)

rmdir /s /q "%STAGE%" >nul 2>&1

echo.
echo ============================================================================
echo  [OK] Paquete de distribucion listo:
echo       %ZIP_OUT%
echo  Contenido: ayudante.lava + ayudante.data\*.lava + .cgp + calendario_eventos.csv
echo  ^(Excluye config_rutas.txt, logs, red_simulada e inventarios^)
echo ============================================================================
echo.
pause
exit /b 0
