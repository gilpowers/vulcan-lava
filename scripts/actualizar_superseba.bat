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
REM   2) Actualiza ayudante.lava y ayudante.data\*.lava/.gpan/.cgp y
REM      calendario_eventos.txt SIN tocar config_rutas.txt, rutas.txt,
REM      calendario_personal.txt, calendario_personal.csv, logs ni planes.
REM   3) Compila ayudante.data\ayudante_paneles.gpan -> .cgp con pc.exe.
REM   4) Se auto-actualiza a si mismo si hay cambios en el repositorio.
REM
REM Uso:
REM   actualizar_superseba.bat              -> baja rama main y compila
REM   actualizar_superseba.bat v2.6-estable -> baja tag/rama v2.6-estable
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

set "VER_ACTUAL=(no instalada)"
if exist "%SCRIPT_DIR%ayudante.lava" (
    for /f "usebackq delims=" %%V in (`powershell -NoProfile -Command "$m = Select-String -Path '%SCRIPT_DIR%ayudante.lava' -Pattern '^#\s*Version:\s*(.+)$' | Select-Object -First 1; if ($m) { $m.Matches[0].Groups[1].Value.Trim() }"`) do (
        set "VER_ACTUAL=%%V"
    )
)

echo ============================================================================
echo  SuperSeba - Actualizador desde GitHub (sin Git) + Compilador GPAN
echo ============================================================================
echo  Carpeta destino: %SCRIPT_DIR%
echo  Version actual:  %VER_ACTUAL%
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
REM [1/3] Obtener ZIP (desde disco o desde GitHub publico con PowerShell)
REM ----------------------------------------------------------------------------
if defined LOCAL_ZIP goto :step1_local

echo [1/3] Descargando %OWNER%/%REPO% ^(ref: %REF%^) desde GitHub...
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
echo [1/3] Usando ZIP local...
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

REM Leer la version nueva del asistente desde el paquete descargado
set "VER_NUEVA=(desconocida)"
for /f "usebackq delims=" %%V in (`powershell -NoProfile -Command "$m = Select-String -Path '%SRC_SCRIPTS%\ayudante.lava' -Pattern '^#\s*Version:\s*(.+)$' | Select-Object -First 1; if ($m) { $m.Matches[0].Groups[1].Value.Trim() }"`) do (
    set "VER_NUEVA=%%V"
)
echo.
echo  Actualizando asistente:
echo    De: %VER_ACTUAL%
echo    A:  %VER_NUEVA%
echo.

REM ----------------------------------------------------------------------------
REM [2/3] Actualizar codigo fuente sin tocar configuracion ni inventarios locales
REM ----------------------------------------------------------------------------
echo [2/3] Actualizando scripts a %VER_NUEVA% ^(conservando config_rutas.txt, calendario_personal.txt, planes y logs^)...
if not exist "%DATA_DIR%" mkdir "%DATA_DIR%" >nul

copy /y "%SRC_SCRIPTS%\ayudante.lava" "%SCRIPT_DIR%" >nul

if exist "%SRC_SCRIPTS%\ayudante.data\*.lava"                 copy /y "%SRC_SCRIPTS%\ayudante.data\*.lava"                 "%DATA_DIR%\" >nul
if exist "%SRC_SCRIPTS%\ayudante.data\*.py"                   copy /y "%SRC_SCRIPTS%\ayudante.data\*.py"                   "%DATA_DIR%\" >nul
if exist "%SRC_SCRIPTS%\ayudante.data\*.gpan"                 copy /y "%SRC_SCRIPTS%\ayudante.data\*.gpan"                 "%DATA_DIR%\" >nul
if exist "%SRC_SCRIPTS%\ayudante.data\*.cgp"                  copy /y "%SRC_SCRIPTS%\ayudante.data\*.cgp"                  "%DATA_DIR%\" >nul
if exist "%SRC_SCRIPTS%\ayudante.data\calendario_eventos.txt" copy /y "%SRC_SCRIPTS%\ayudante.data\calendario_eventos.txt" "%DATA_DIR%\" >nul
if exist "%DATA_DIR%\calendario_eventos.csv" del /f /q "%DATA_DIR%\calendario_eventos.csv" >nul
if exist "%DATA_DIR%\actualizar_planes.lava"  del /f /q "%DATA_DIR%\actualizar_planes.lava" >nul
if exist "%DATA_DIR%\subidor.lava"            del /f /q "%DATA_DIR%\subidor.lava" >nul

echo [OK] Archivos actualizados desde %SRC_SCRIPTS%

REM ----------------------------------------------------------------------------
REM [3/3] Compilar GPAN con pc.exe de Maptek Vulcan 11 (oficial) / 12
REM ----------------------------------------------------------------------------
echo.
echo [3/3] Buscando compilador GPAN ^(pc.exe^) y compilando paneles...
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
    pushd "%DATA_DIR%"
    for %%F in ("*.gpan") do (
        echo       Compilando: %%~nxF
        "%PC_EXE%" "%%~nxF"
        if errorlevel 1 (
            popd
            echo [ERROR] Fallo al compilar %%~nxF
            goto :cleanup_fail
        )
        if exist "%%~nF.cgp" echo       [OK] Generado: %%~nF.cgp
    )
    popd
    echo [OK] Paneles GPAN compilados correctamente.
)

set "SELF_UPD="
if exist "%SRC_SCRIPTS%\actualizar_superseba.bat" (
    fc /b "%SRC_SCRIPTS%\actualizar_superseba.bat" "%~f0" >nul 2>&1
    if errorlevel 1 set "SELF_UPD=%SRC_SCRIPTS%\actualizar_superseba.bat"
)

echo.
echo ============================================================================
echo  [OK] SuperSeba actualizado a: %VER_NUEVA%
echo       Listo para usar en Maptek Vulcan 11.
echo       Tus archivos config_rutas.txt, calendario_personal.txt, planes\ y
echo       logs NO fueron modificados.
echo ============================================================================
echo.
if defined SELF_UPD copy /y "%SELF_UPD%" "%~f0" >nul & rmdir /s /q "%WORK_DIR%" >nul 2>&1 & echo  [OK] actualizar_superseba.bat auto-actualizado a la ultima version. & echo. & pause & exit /b 0
rmdir /s /q "%WORK_DIR%" >nul 2>&1
pause
exit /b 0

:cleanup_fail
if exist "%WORK_DIR%" rmdir /s /q "%WORK_DIR%" >nul 2>&1
echo.
pause
exit /b 1
