@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

REM ============================================================================
REM actualizar_superseba.bat - Actualizador sin Git (Opcion C: PowerShell)
REM Repositorio publico: https://github.com/gilpowers/vulcan-lava
REM
REM Que hace:
REM   1) Descarga el ultimo snapshot desde GitHub (rama main por defecto, sin
REM      token ni Git instalado). Tambien acepta arrastrar y soltar un .zip.
REM   2) Actualiza ayudante.lava, limites_*.lava y ayudante.data\*.lava/.gpan
REM      SIN tocar config_rutas.txt, rutas.txt, logs ni inventarios/planes.
REM   3) Compila ayudante.data\ayudante_paneles.gpan -> .cgp con pc.exe.
REM   4) Genera SuperSeba_dist.zip limpio listo para compartir.
REM
REM Uso:
REM   actualizar_superseba.bat              -> baja rama main y compila
REM   actualizar_superseba.bat v1.2         -> baja tag/rama v1.2
REM   (Arrastrar un .zip sobre este .bat)   -> instala desde ZIP local sin red
REM ============================================================================

set "OWNER=gilpowers"
set "REPO=vulcan-lava"
set "REF=main"
set "LOCAL_ZIP="
set "SCRIPT_DIR=%~dp0"
set "DATA_DIR=%SCRIPT_DIR%ayudante.data"

if not "%~1"=="" (
    if exist "%~1" (
        set "LOCAL_ZIP=%~f1"
    ) else (
        set "REF=%~1"
    )
)

echo ============================================================================
echo  SuperSeba - Actualizador desde GitHub (sin Git) + Compilador GPAN
echo ============================================================================
echo  Carpeta destino: %SCRIPT_DIR%
if defined LOCAL_ZIP (
    echo  Modo:            ZIP local ^(arrastrar y soltar^)
    echo  Archivo:         %LOCAL_ZIP%
) else (
    echo  Modo:            GitHub publico ^(%OWNER%/%REPO% @ %REF%^)
)
echo.

set "WORK_DIR=%TEMP%\SuperSeba_upd_%RANDOM%_%RANDOM%"
set "ZIP_FILE=%WORK_DIR%\repo.zip"
set "EXT_DIR=%WORK_DIR%\extracted"
mkdir "%WORK_DIR%" >nul 2>&1

REM ----------------------------------------------------------------------------
REM [1/4] Obtener ZIP (desde disco o desde GitHub publico con PowerShell)
REM ----------------------------------------------------------------------------
if defined LOCAL_ZIP goto :step1_local

echo [1/4] Descargando %OWNER%/%REPO% ^(ref: %REF%^) desde GitHub...
set "ZIP_URL=https://api.github.com/repos/%OWNER%/%REPO%/zipball/%REF%"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; [System.Net.WebRequest]::DefaultWebProxy.Credentials=[System.Net.CredentialCache]::DefaultNetworkCredentials; Invoke-WebRequest -Uri $env:ZIP_URL -Headers @{'User-Agent'='SuperSeba-Updater';'Accept'='application/vnd.github+json'} -OutFile $env:ZIP_FILE -UseBasicParsing"
if errorlevel 1 (
    echo.
    echo [ERROR] Fallo la descarga desde GitHub.
    echo         Si el firewall bloquea PowerShell, descargue el ZIP desde GitHub en el navegador
    echo         ^(Code ^> Download ZIP^) y arrastrelo sobre actualizar_superseba.bat.
    goto :cleanup_fail
)
goto :step1_extract

:step1_local
echo [1/4] Usando ZIP local...
copy /y "%LOCAL_ZIP%" "%ZIP_FILE%" >nul
if errorlevel 1 (
    echo [ERROR] No se pudo copiar el ZIP local.
    goto :cleanup_fail
)

:step1_extract

echo       Extrayendo paquete...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "$ErrorActionPreference = 'Stop'; Expand-Archive -Path $env:ZIP_FILE -DestinationPath $env:EXT_DIR -Force"
if errorlevel 1 (
    echo [ERROR] No se pudo descomprimir el archivo ZIP.
    goto :cleanup_fail
)

REM Detectar la carpeta scripts\ dentro del ZIP extraido (GitHub crea una raiz <owner>-<repo>-<sha>\)
set "SRC_SCRIPTS="
if exist "%EXT_DIR%\scripts\ayudante.lava" (
    set "SRC_SCRIPTS=%EXT_DIR%\scripts"
) else if exist "%EXT_DIR%\ayudante.lava" (
    set "SRC_SCRIPTS=%EXT_DIR%"
) else (
    for /d %%D in ("%EXT_DIR%\*") do (
        if not defined SRC_SCRIPTS (
            if exist "%%~fD\scripts\ayudante.lava" set "SRC_SCRIPTS=%%~fD\scripts"
            if not defined SRC_SCRIPTS if exist "%%~fD\ayudante.lava" set "SRC_SCRIPTS=%%~fD"
        )
    )
)

if not defined SRC_SCRIPTS (
    echo [ERROR] No se encontro ayudante.lava dentro del ZIP descargado.
    goto :cleanup_fail
)

REM ----------------------------------------------------------------------------
REM [2/4] Actualizar codigo fuente sin tocar configuracion ni inventarios locales
REM ----------------------------------------------------------------------------
echo [2/4] Actualizando scripts ^(conservando config_rutas.txt, planes y logs^)...
if not exist "%DATA_DIR%" mkdir "%DATA_DIR%" >nul

copy /y "%SRC_SCRIPTS%\ayudante.lava" "%SCRIPT_DIR%" >nul
if exist "%SRC_SCRIPTS%\publicar.bat" copy /y "%SRC_SCRIPTS%\publicar.bat" "%SCRIPT_DIR%" >nul
if exist "%SCRIPT_DIR%limites_minas.lava"   del /f /q "%SCRIPT_DIR%limites_minas.lava"   >nul 2>&1
if exist "%SCRIPT_DIR%limites_bloques.lava" del /f /q "%SCRIPT_DIR%limites_bloques.lava" >nul 2>&1

if exist "%SRC_SCRIPTS%\ayudante.data\*.lava"                copy /y "%SRC_SCRIPTS%\ayudante.data\*.lava"                "%DATA_DIR%\" >nul
if exist "%SRC_SCRIPTS%\ayudante.data\*.gpan"                copy /y "%SRC_SCRIPTS%\ayudante.data\*.gpan"                "%DATA_DIR%\" >nul
if exist "%SRC_SCRIPTS%\ayudante.data\*.cgp"                 copy /y "%SRC_SCRIPTS%\ayudante.data\*.cgp"                 "%DATA_DIR%\" >nul
if exist "%SRC_SCRIPTS%\ayudante.data\calendario_eventos.csv" copy /y "%SRC_SCRIPTS%\ayudante.data\calendario_eventos.csv" "%DATA_DIR%\" >nul

echo [OK] Archivos actualizados desde %SRC_SCRIPTS%

REM ----------------------------------------------------------------------------
REM [3/4] Compilar GPAN con pc.exe de Maptek Vulcan 11 (oficial) / 12
REM ----------------------------------------------------------------------------
echo.
echo [3/4] Buscando compilador GPAN ^(pc.exe^) y compilando paneles...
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
    echo [AVISO] No se encontro pc.exe. Se mantendra el .cgp incluido en el repositorio ^(si existe^).
) else (
    echo       Compilador: %PC_EXE%
    for %%F in ("%DATA_DIR%\*.gpan") do (
        echo       Compilando: %%~nxF
        "%PC_EXE%" "%%~fF"
        if errorlevel 1 (
            echo [ERROR] Fallo al compilar %%~nxF
            goto :cleanup_fail
        )
    )
    echo [OK] Paneles GPAN compilados correctamente.
)

REM ----------------------------------------------------------------------------
REM [4/4] Generar paquete limpio SuperSeba_dist.zip
REM ----------------------------------------------------------------------------
echo.
echo [4/4] Empaquetando SuperSeba_dist.zip ^(solo producto limpio^)...
set "STAGE=%WORK_DIR%\stage"
set "ZIP_OUT=%SCRIPT_DIR%SuperSeba_dist.zip"

mkdir "%STAGE%\ayudante.data" >nul
copy /y "%SCRIPT_DIR%ayudante.lava"        "%STAGE%\" >nul
copy /y "%DATA_DIR%\*.lava"                "%STAGE%\ayudante.data\" >nul
if exist "%DATA_DIR%\*.cgp"                 copy /y "%DATA_DIR%\*.cgp"                 "%STAGE%\ayudante.data\" >nul
if exist "%DATA_DIR%\calendario_eventos.csv" copy /y "%DATA_DIR%\calendario_eventos.csv" "%STAGE%\ayudante.data\" >nul

if exist "%ZIP_OUT%" del /f /q "%ZIP_OUT%"
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "$ProgressPreference='SilentlyContinue'; Compress-Archive -Path '%STAGE%\*' -DestinationPath '%ZIP_OUT%' -Force"
if errorlevel 1 (
    echo [AVISO] No se pudo generar SuperSeba_dist.zip, pero la instalacion local quedo actualizada.
) else (
    echo [OK] Paquete generado: %ZIP_OUT%
)

rmdir /s /q "%WORK_DIR%" >nul 2>&1

echo.
echo ============================================================================
echo  [OK] SuperSeba actualizado y listo para usar en Maptek Vulcan 11.
echo       Tus archivos config_rutas.txt, planes\ y logs NO fueron modificados.
echo ============================================================================
echo.
pause
exit /b 0

:cleanup_fail
if exist "%WORK_DIR%" rmdir /s /q "%WORK_DIR%" >nul 2>&1
echo.
pause
exit /b 1
