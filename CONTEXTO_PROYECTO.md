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
  - `ayudante_paneles.gpan` (`v1.14`) + `ayudante_paneles.cgp`: especificación GPAN consolidada (`15` paneles planos, menú `1..6` en 3 bloques titulados *Visualizar / Crear / Configurar*, `vis_bloque` con `cmb_corte`, `chk_canaletas`, `chk_sondajes` y `chk_cavs` desmarcado por defecto).
  - `configurador_rutas.lava` (`v2.3`): **configurador nativo Lava + GPAN** con menú vertical de 3 botones (*Rutas en Red*, *Rutas Locales*, *Vínculos Simbólicos*), orden `1) Canaletas / 2) Sondajes`, `SOLIDOS_LOCAL`, guardado independiente en `config_rutas.txt` y regeneración automática de `scripts/rutas.txt` para `nuevo_sol.py`.
  - `actualizar_planes.lava` (`v1.3`): carga un `Modelo` o `-- TODOS --` desde `EJES_ARCHD_DIR` vía `FILES_DESIGN_LDARCH`, sincroniza por fecha `SOLIDOS_DIR\<Modelo>` → `SOLIDOS_LOCAL\<Modelo>` y muestra los últimos `10` registros de `EJES_ARCHD_DIR\log_cambios.csv`.
  - `visualizar_por_bloque.lava` (`v2.15`): visualizador **100% local por defecto** (`SOLIDOS_LOCAL`, `CAVIDADES_LOCAL`, DGD local); muestra **`Nombre_Amistoso`**, abre automáticamente la layer del modelo, carga topos en lote sin diálogos, aplica **cortes automáticos (`VIEW_SEC_CREATE`: Planta Z / Longitudinal 2 puntos)**, carga **Geología (`Canaletas` / `Sondajes`) con filtro espacial `±50 m`** vía `GEOL_DRILL_LOAD` (`restrict=1`), e imprime el informe mensual en formato `mmm-yy` con `Oz Au Tot`, **Ley Au (g/t)** y **Oz Au / metro**.
  - `generar_inventario.lava` (`v1.8`): generador portable de `inventario_*.csv` (con `Min_X..Max_Z` por bloque en `inventario_bloques.csv`) + cruce con `CWH_TOTAL.csv` para crear `Nombre_Amistoso`, `inventario_mensual_bloques.csv` y los `331` CSV livianos por bloque en `scripts/data/reportes_bloques/`.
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

- **Estructura estándar de entrega de un Plan LP (`ejemplos/lista_budget.txt`):**
  - En el año se emiten varios planes LP oficiales (**Budget**, **FC 0+12**, **FC 3+9**, **FC 6+6**, **FC 9+3**) que luego se actualizan por MP en los **trimestrales móviles**.
  - Cada plan LP viene bajo `<Plan>\01.Plan_Entregables\` con 8 subcarpetas (`1-Plan Minero`, `2-Alimentacion_Planta`, `3-Carga HYP`, `4-Produccion Planta`, `5-Plan Minero Detalle_Sector`, `6-Ejes`, `7-Solidos`, `8-Otros`).
  - **Vínculo con los insumos del ayudante:**
    - **Líneas (`.arch_d`)** → `01.Plan_Entregables\6-Ejes\aux_ejes_<plan>_<modelo>.arch_d` (9 modelos + respaldo `.7z`) → corresponde a `EJES_ARCHD_DIR`.
    - **Sólidos (`.00t`)** → `01.Plan_Entregables\7-Solidos\Solidos_Oficiales_<plan>.tri.7z` (se entrega comprimido en `.7z`; al descomprimir genera la carpeta `.tri\<Modelo>\<Año>\<Mes>.tri\*.00t`) → corresponde a `SOLIDOS_DIR` / `SOLIDOS_LOCAL`.
    - **Datos de inventario (`CWH` y `REPORT_MONTH`)** → `01.Plan_Entregables\5-Plan Minero Detalle_Sector\Detalle_CWH\CWH_PLAN_<plan>.xlsx` (origen de `CWH_TOTAL.csv`) y `5-Plan Minero Detalle_Sector\Plan_Detalle_Activity_by_period\REPORT_MONTH\REPORT MONTH <MODELO>.csv`.
  - **Arquitectura objetivo para futuro fork `multi-plan` (3 slots fijos, `main` queda como versión estable):**
    - **`1. BUDGET`** *(Solo lectura, anual)*: línea base oficial de todo el año.
    - **`2. FORECAST`** *(Solo lectura, cada 3 meses)*: plan LP del Q (`0+12`, `3+9`, `6+6`, `9+3`).
    - **`3. TRIMESTRAL`** *(Lectura/Escritura, móvil)*: plan MP en trabajo; **único destino de `subidor.lava`** (`backup/` y `log_cambios.csv`), sin sobrescribir nunca `BUDGET` ni `FORECAST`.
    - Inventarios aislados en `scripts/data/planes/<slot>/` (Topos, Geología y Cavidades siguen globales); `normalizar_modelo` genérico por nombre de mina sin depender del prefijo `budget_2027`.
    - **Comparador mensual (CSV + 3D en Vulcan):** `BUDGET vs TRIMESTRAL`, `FORECAST vs TRIMESTRAL` y `BUDGET vs FORECAST`, con tabla de deltas (`Δ Des`, `Δ Prep`, `Δ Drift`, `Δ Bench`, `Δ Oz Au`, `Δ Ley g/t`, bloques que entran/salen/se desplazan) y superposición espacial de sólidos/ejes por mes o bloque (y cruce por proximidad XYZ).

---

## 4. Lista de Pendientes (por prioridad)
1. **Validar `visualizar_por_bloque.lava` (`v2.15`) y `generar_inventario.lava` (`v1.8`) en Vulcan:** regenerar inventario para poblar `Min_X..Max_Z` y probar cortes automáticos (`Planta` / `Longitudinal`), informe `mmm-yy` (`Oz Au Tot`, Ley Au g/t, Oz/m), Geología `±50 m` (`Canaletas` / `Sondajes`) y cavidades desmarcadas por defecto.
2. **Completar importaciones adicionales de `.arch_d`:**
   - **Hecho (`subidor.lava` `v2.5` + `actualizar_planes.lava` `v1.3`):** Validado en Vulcan.
   - Pendiente: Sumar importación de `.arch_d` para *Proyectos*, *Troyas* y *Rutas*.
3. **Reportes y auditoría de inventario (`CWH_TOTAL.csv`):**
   - **Hecho:** Fechas `YYYY-MM-DD`, `Nombre_Amistoso`, `inventario_mensual_bloques.csv`, `331` CSV en `reportes_bloques/`, formato `mmm-yy`, `Oz Au Tot`, KPIs (Ley Au g/t y Oz/m) y cortes automáticos `VIEW_SEC_CREATE` (`Planta` y `Longitudinal`).
   - Pendiente: Auditoría de brechas (`385` objetos sin match en `CWH_TOTAL.csv` y actividades `2026`/`2027` sin respaldo en inventario).
4. **Centralizar tareas sobre `.arch_d` / diseño (`herramientas_diseno.lava`):** largo de polilíneas y pendientes, unir líneas (`megajoint.lava` reparado), limpiador de duplicados (port de `limpiador.py`) y auditoría de `(SIN_BLOQUE)`.
5. **Integrar Puntos CSV (`TARUGOS`, `Q_BARTON`) con filtro espacial XYZ en `visualizar_por_bloque.lava`** *(Geología Canaletas/Sondajes `±50 m` y `Min_X..Max_Z` ya implementados).*
6. **Futuro fork / rama `multi-plan`:** implementar arquitectura de 3 slots fijos (`BUDGET`, `FORECAST`, `TRIMESTRAL`) y comparador mensual CSV + 3D en Vulcan manteniendo `main` como versión estable.
7. **En pausa / Stand-by:**
   - `nuevo_sol.py` (`v1.3`, ejecutado desde Windows vía `updater-ninja.bat` / `launcher.bat`): futuras mejoras para versión genérica de actualización de sólidos.
   - Pintar sólidos por Modelo / Bloque / Mes (`Year`, `Mes`).
   - `Bloques_Asociados` en el inventario.
