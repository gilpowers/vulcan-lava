# Contexto y Estado del Proyecto `vulcan-lava` (`ayudante.lava`)

Documento de referencia para retomar el trabajo en nuevas conversaciones partiendo directamente desde el contenido de la carpeta.

## 1. Objetivo General
Construir **`ayudante.lava`**, una suite modular en **Lava (Perl de Maptek Vulcan)** para automatizar 3 pilares:
1. **Importación:** topografías `.dwg`, proyectos `.arch_d`, puntos/líneas (`Q_Barton`, `Tarugos`, `Troyas`, `Rutas`), datos de geología (Canaletas/Sondajes `.isis`) y cavidades/sólidos `.00t`.
2. **Visualización:** aislar objetos por `Modelo` y `Bloque` (Template `LP`, Atributo `Bloque`) cruzando un **inventario CSV** con sólidos `.00t`, cavidades (`MOD_CAV_LITE.tri`, margen `0 m` en XYZ) y topografías (`±10 m` desde `Base_Z`/`Techo_Z` de los sólidos `BE*`).
3. **Actualización y Control de Cambios:** subir `.arch_d` modificados a la red, respaldar la versión anterior con fecha (`backup/`), detectar `object_name` (`POLHED`) modificados y registrar `Bloque`, `Usuario` (`$ENV{USERNAME}`) y `Motivo` en `log_cambios.csv`, mostrándolo luego al importar modelos.

---

## 2. Estado Actual de `scripts/` y `scripts/data/`
- **En `scripts/` (raíz del producto):**
  - `ayudante.lava` (`v3.6`): **único `.lava` en la raíz**. Menú principal (`1..6`, solo GPAN) que invoca los módulos de `scripts/data/` (incluido `configurador_rutas.lava` en opción `6`); `nuevo_sol` se ejecuta únicamente desde Windows (`updater-ninja.bat` / `launcher.bat`).
  - `compilar_gpan.bat`: compila `scripts/data/ayudante_paneles.gpan` → `scripts/data/ayudante_paneles.cgp` usando `pc.exe`.
  - `nuevo_sol.py` (`v1.3`) + `rutas.txt` + `updater-ninja.bat`: sincronizador de sólidos ejecutado desde Windows (busca Python 3.7+ automáticamente, log `nuevo_sol.log` y filtro CLI `--modelo <NOMBRE>`).
  - `launcher_gui.py` (`v2.1`), `launcher.py` + `launcher.bat`: lanzadores gráfico y consola para scripts Python.
- **En `scripts/data/` (módulos `.lava`, paneles GPAN e inventarios CSV):**
  - `ayudante_paneles.gpan` (`v1.10`) + `ayudante_paneles.cgp`: especificación GPAN consolidada (`15` paneles planos, menú `1..6` sin botón `nuevo_sol`, `cfg_local` con `SOLIDOS_LOCAL`).
  - `configurador_rutas.lava` (`v2.3`): **configurador nativo Lava + GPAN** con menú vertical de 3 botones (*Rutas en Red*, *Rutas Locales*, *Vínculos Simbólicos*), orden `1) Canaletas / 2) Sondajes`, `SOLIDOS_LOCAL`, guardado independiente en `config_rutas.txt` y regeneración automática de `scripts/rutas.txt` para `nuevo_sol.py`.
  - `actualizar_planes.lava` (`v1.3`): carga un `Modelo` o `-- TODOS --` desde `EJES_ARCHD_DIR` vía `FILES_DESIGN_LDARCH`, sincroniza por fecha `SOLIDOS_DIR\<Modelo>` → `SOLIDOS_LOCAL\<Modelo>` y muestra los últimos `10` registros de `EJES_ARCHD_DIR\log_cambios.csv`.
  - `visualizar_por_bloque.lava` (`v2.9`): visualizador **100% local por defecto** (`SOLIDOS_LOCAL`, `CAVIDADES_LOCAL`, DGD local); al marcar *"Actualizar desde red"* actualiza únicamente **Plan** (`.arch_d` + `log_cambios.csv` + sólidos del bloque `SOLIDOS_DIR -> SOLIDOS_LOCAL`) y **Topografías** (`.dwg`). Las cavidades siempre se cargan desde `CAVIDADES_LOCAL` (se actualizan aparte con `updater-ninja.bat` desde Windows).
  - `generar_inventario.lava` (`v1.6`): generador portable de `inventario_*.csv` en `scripts/data/` (`3.817` sólidos, `63` cavidades, `5.261` objetos, `343` bloques; más `inventario_resumen_bloques.csv`).
  - `topos_2027_r5.lava` (`v5.3`): importador GPAN en 4 columnas (`39` niveles + *Seleccionar todo*) y limpieza delta de `.00t`.
  - `geologia_generico.lava` (`v1.5`): checkboxes `chk_canaletas`/`chk_sondajes` y botones verticales `Cargar` / `Actualizar y Cargar` (validado OK).
  - `importar_csv_generico.lava` (`v1.6`): botones directos `TARUGOS` y `Q_BARTON`.
  - `subidor.lava` (`v2.5`): **validado OK en Vulcan**. Archiva layer por `Modelo` con `FILES_DESIGN_ARCHIVE` (`ignore`, `.ARCH_D`), respalda en `EJES_ARCHD_DIR\backup/`, diff de `POLHED` y escribe `EJES_ARCHD_DIR\log_cambios.csv`.

---

## 3. Hallazgos Técnicos y Convenciones
- **Documentación oficial:** `documentacion/File_html/` contiene `File.chm` descompilado (`File/Lava/`, `File/Macro/`, `File/Python/`).
- **Atributos y Bloques válidos:** las líneas usan `BK_54` y los `.00t` usan `Bk_54`; siempre normalizar con `uc()`/`lc()`. Valores como `MIL_W` y `C&F` son bloques válidos; los vacíos quedan como `(SIN_BLOQUE)`.
- **Codificación de nombres (`Object_Name`):** sigue `<TIPO>_<NIVEL>_<DIRECCION>_<DIFERENCIADOR>_<VETA>_<SEGMENTO>` (ej. `DRIFT_1066_E_0_RAF2_1`). En `.00t`, `<TIPO>_<VETA>_<NIVEL>_<POS>_<ID>.00t` (ej. `BE_RAF2_1075_0000085_107.00t`).
- **Triangulaciones:** `vulcan::tri_attributes` lee atributos de `.00t`; `Triangulation` lee vértices (`point($i)`) para cajas XYZ; `FILES_UNDER_REMALL` limpia triangulaciones cargadas; `TRI_UTE_LOAD:<ruta1>;<ruta2>` las carga en lote.
- **Geología XYZ:** descartado el filtro por collares en `vulcan::isisdb` porque no representa la traza completa; se usará el parámetro `"Extents" => [[min_x, min_y, min_z], [max_x, max_y, max_z]]` en `GEOL_DRILL_LOAD`.
- **Clava:** Vulcan solo permite cifrar scripts Clava desde Maptek; no hay compilador abierto para usuarios.
- **Vínculos cortos OneDrive:** implementados en `scripts/data/configurador_rutas.lava` (`v2.3`, GPAN nativo) usando `cmd /c mklink /J` (no requiere permisos de Administrador).
- **Datos externos (`ejemplos/informacion/`):** `CWH_TOTAL.csv` (`18.386` filas, `71` cols, 9 modelos, ANSI/cp1252, fechas mixtas `YYYY-MM-DD`/`DD-MM-YY`) calza por `Activity Name` con `inventario_solidos.csv` (`3.817/3.817`, `100%`), `inventario_objetos.csv` (`4.876/5.261`, `92,7%`) y `inventario_bloques.csv` (`114/115` bloques únicos, `99,1%`). Los 9 `REPORT MONTH *.csv` traen 4 secciones apiladas (`Quantity`, `OZ_AU`, `OZ_AG`, `TON_ZN`); `REPORT MONTH MINA ESTE.csv` difiere en columnas (`SOPORTE` en vez de `RIESGO_GEO1`/`RIESGO_GEO2`/`TIPO DE RESERVA`). En `inventario_solidos.csv` existen columnas duplicadas por case (`Modelo`/`MODELO`, `RECATEGORY`/`recategory`).

---

## 4. Lista de Pendientes (por prioridad)
1. **Compilar `scripts/data/ayudante_paneles.gpan` (`v1.10`) y probar `visualizar_por_bloque.lava` (`v2.9`) en Vulcan** *(Subidor `v2.5`, Actualizar Planes `v1.3`, Geología `v1.5` y Configurador `v2.3` ya validados OK; falta validar `visualizar_por_bloque.lava` `v2.9` en modo local y con "Actualizar desde red").*
2. **Completar importaciones adicionales de `.arch_d`:**
   - **Hecho (`subidor.lava` `v2.5` + `actualizar_planes.lava` `v1.3`):** Validado en Vulcan (`FILES_DESIGN_ARCHIVE`, diff `POLHED`, backup, `log_cambios.csv` en `EJES_ARCHD_DIR` y sincronización de `SOLIDOS_DIR -> SOLIDOS_LOCAL`).
   - Pendiente: Sumar importación de `.arch_d` para *Proyectos*, *Troyas* y *Rutas*.
3. **Reportes y resúmenes de inventario (cruce con `ejemplos/informacion/`):**
   - **Hecho:** Fechas `Start`/`Finish` de `CWH_TOTAL.csv` estandarizadas a `YYYY-MM-DD` (`18.385 / 18.386` filas actualizadas).
   - **Hecho:** Compilado `scripts/inventario_resumen_bloques.csv` (`617` filas: `332` en ambos, `11` solo Vulcan, `274` solo Plan) con `TON_RES`, `OZ_AU`, `OZ_AG`, `TON_ZN`, `METROS`, `TON_BE`, `TON_DR`, `TON_BE_DR`, `Start_Min`, `Finish_Max`, `Anios_Plan`. *(Nota: `CWH_TOTAL.csv` trae literal `#NULL!` en algunos bloques; evaluar mapear a `(SIN_BLOQUE)`.)*
   - Pendiente: Resumen mensual por `Modelo` / `Año` / `Mes` (`Mes_Filtro`) usando `CWH_TOTAL.csv` y/o los `REPORT MONTH *.csv` (mapeando por nombre de columna y separando las 4 secciones apiladas).
   - Pendiente: Auditoría de brechas (los `385` `Object_Name` de `inventario_objetos.csv` sin match en `CWH_TOTAL.csv`, y actividades planificadas `2026`/`2027` sin sólido/línea en el inventario).
   - Pendiente: Enriquecer `inventario_bloques.csv` con métricas clave para contexto en el visualizador (y revisar columnas duplicadas por case en `inventario_solidos.csv`).
4. **Centralizar tareas sobre `.arch_d` / diseño (`herramientas_diseno.lava`):** largo de polilíneas y pendientes, unir líneas (`megajoint.lava` reparado), limpiador de duplicados (port de `limpiador.py`) y auditoría de `(SIN_BLOQUE)`.
5. ~~**Ensamblar todos los módulos en `ayudante.lava`**~~ *(hecho en `v3.6`, menú `1..6` solo GPAN, 100% independiente de Python).*
6. ~~**Construir Configurador (`configurador_rutas.lava` + `config_rutas.txt` + `rutas.txt` + `mklink /J`)**~~ *(hecho en `v2.3` con paneles planos, `SOLIDOS_LOCAL`, orden `1) Canaletas / 2) Sondajes` y regeneración automática de `rutas.txt`).*
7. **Integrar Geología y Puntos CSV con filtro espacial XYZ en `visualizar_por_bloque.lava`:**
   - Exportar `Min_X..Max_Z` por bloque desde `generar_inventario.lava` en `inventario_bloques.csv`.
   - Al elegir un `Bloque` en `visualizar_por_bloque.lava`, ofrecer checkboxes opcionales para cargar **Geología (Canaletas/Sondajes)** vía `"Extents"` en `GEOL_DRILL_LOAD` y **Puntos CSV (`TARUGOS`, `Q_BARTON`)** filtrados espacialmente por las coordenadas XYZ del bloque.
8. **En pausa / Stand-by:**
   - `nuevo_sol.py` (`v1.3`, ejecutado desde Windows vía `updater-ninja.bat` / `launcher.bat`): futuras mejoras para versión genérica de actualización de sólidos (cavidades, estructuras, etc.).
   - Pintar sólidos por Modelo / Bloque / Mes (`Year`, `Mes`).
   - `Bloques_Asociados` en el inventario.
   - ~~Limpieza menor en `ejemplos/` y `scripts/` (`launcher.py` duplicado, `ritmos.py`, zips, COBOL, demos, `LEEME.txt`).~~ *(eliminados)*
