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
  - `ayudante.lava` (`v3.2`): **único `.lava` en la raíz**. Menú principal (`1..7`, solo GPAN) que invoca los módulos de `scripts/data/` (incluido `configurador_rutas.lava`) y verifica/instala Python vía `winget` al lanzar `nuevo_sol.py`.
  - `compilar_gpan.bat`: compila `scripts/data/ayudante_paneles.gpan` → `scripts/data/ayudante_paneles.cgp` usando `pc.exe`.
  - `configurador_rutas.py` (`v1.5`): interfaz Tkinter sin presets para `scripts/config_rutas.txt` (`1. Carpetas de Red` → `2. Carpetas Locales` → `3. Vínculos Cortos mklink /J`) agrupada en **Topografías**, **Plan**, **Geología** y **Otros** (incluye `CAVIDADES_LOCAL`, `EJES_ARCHD_DIR` unificado y `Solidos Plan (.00t)`).
  - `nuevo_sol.py` (`v1.2`) + `rutas.txt` + `updater-ninja.bat`: sincronizador de sólidos con rutas relativas a `SCRIPT_DIR` y log `nuevo_sol.log` (lanzado en modo `--ninja` desde la opción `6` de `ayudante.lava`).
  - `launcher_gui.py` (`v2.1`), `launcher.py` + `launcher.bat`: lanzadores gráfico y consola para scripts Python.
- **En `scripts/data/` (módulos `.lava`, paneles GPAN e inventarios CSV):**
  - `ayudante_paneles.gpan` (`v1.6`) + `ayudante_paneles.cgp`: especificación GPAN consolidada (`12` paneles, incluidos `act_red_menu`, `planes_sel` y `config_rutas`).
  - `configurador_rutas.lava` (`v1.0`): **nuevo configurador nativo Lava + GPAN** (3 pestañas / 4 grupos, sin presets, sin depender de Python) con `mklink /J` y validación al guardar.
  - `actualizar_planes.lava` (`v1.1`): carga un `Modelo` o `-- TODOS --` desde `EJES_ARCHD_DIR` vía `FILES_DESIGN_LDARCH` y muestra los últimos `10` registros de `EJES_ARCHD_DIR\log_cambios.csv`.
  - `visualizar_por_bloque.lava` (`v2.7`): visualizador por `Modelo` y `Bloque` con rutas portables y resumen de `log_cambios.csv` al actualizar desde red.
  - `generar_inventario.lava` (`v1.6`): generador portable de `inventario_*.csv` en `scripts/data/` (`3.817` sólidos, `63` cavidades, `5.261` objetos, `343` bloques; más `inventario_resumen_bloques.csv`).
  - `topos_2027_r5.lava` (`v5.3`): importador GPAN en 4 columnas (`39` niveles + *Seleccionar todo*) y limpieza delta de `.00t`.
  - `geologia_generico.lava` (`v1.5`): checkboxes `chk_canaletas`/`chk_sondajes` y botones verticales `Cargar` / `Actualizar y Cargar`.
  - `importar_csv_generico.lava` (`v1.6`): botones directos `TARUGOS` y `Q_BARTON`.
  - `subidor.lava` (`v2.3`): archiva layer por `Modelo` con `FILES_DESIGN_ARCHIVE`, respalda en `EJES_ARCHD_DIR\backup/`, diff de `POLHED` y escribe `EJES_ARCHD_DIR\log_cambios.csv`.

---

## 3. Hallazgos Técnicos y Convenciones
- **Documentación oficial:** `documentacion/File_html/` contiene `File.chm` descompilado (`File/Lava/`, `File/Macro/`, `File/Python/`).
- **Atributos y Bloques válidos:** las líneas usan `BK_54` y los `.00t` usan `Bk_54`; siempre normalizar con `uc()`/`lc()`. Valores como `MIL_W` y `C&F` son bloques válidos; los vacíos quedan como `(SIN_BLOQUE)`.
- **Codificación de nombres (`Object_Name`):** sigue `<TIPO>_<NIVEL>_<DIRECCION>_<DIFERENCIADOR>_<VETA>_<SEGMENTO>` (ej. `DRIFT_1066_E_0_RAF2_1`). En `.00t`, `<TIPO>_<VETA>_<NIVEL>_<POS>_<ID>.00t` (ej. `BE_RAF2_1075_0000085_107.00t`).
- **Triangulaciones:** `vulcan::tri_attributes` lee atributos de `.00t`; `Triangulation` lee vértices (`point($i)`) para cajas XYZ; `FILES_UNDER_REMALL` limpia triangulaciones cargadas; `TRI_UTE_LOAD:<ruta1>;<ruta2>` las carga en lote.
- **Geología XYZ:** descartado el filtro por collares en `vulcan::isisdb` porque no representa la traza completa; se usará el parámetro `"Extents" => [[min_x, min_y, min_z], [max_x, max_y, max_z]]` en `GEOL_DRILL_LOAD`.
- **Clava:** Vulcan solo permite cifrar scripts Clava desde Maptek; no hay compilador abierto para usuarios.
- **Vínculos cortos OneDrive:** implementados en `configurador_rutas.py` (`v1.2`, Tkinter) usando `cmd /c mklink /J` (no requiere permisos de Administrador).
- **Datos externos (`ejemplos/informacion/`):** `CWH_TOTAL.csv` (`18.386` filas, `71` cols, 9 modelos, ANSI/cp1252, fechas mixtas `YYYY-MM-DD`/`DD-MM-YY`) calza por `Activity Name` con `inventario_solidos.csv` (`3.817/3.817`, `100%`), `inventario_objetos.csv` (`4.876/5.261`, `92,7%`) y `inventario_bloques.csv` (`114/115` bloques únicos, `99,1%`). Los 9 `REPORT MONTH *.csv` traen 4 secciones apiladas (`Quantity`, `OZ_AU`, `OZ_AG`, `TON_ZN`); `REPORT MONTH MINA ESTE.csv` difiere en columnas (`SOPORTE` en vez de `RIESGO_GEO1`/`RIESGO_GEO2`/`TIPO DE RESERVA`). En `inventario_solidos.csv` existen columnas duplicadas por case (`Modelo`/`MODELO`, `RECATEGORY`/`recategory`).

---

## 4. Lista de Pendientes (por prioridad)
1. **Compilar `scripts/ayudante_paneles.gpan` (`v1.5`) y probar `ayudante.lava` (`v3.0`) en Vulcan** *(ejecutar `scripts/compilar_gpan.bat` para regenerar `ayudante_paneles.cgp` y probar `actualizar_planes.lava`, `visualizar_por_bloque.lava` `v2.6`, `geologia_generico.lava` `v1.4` y `subidor.lava` `v2.2`).*
2. **Completar importaciones adicionales de `.arch_d`:**
   - **Hecho (`subidor.lava` `v2.2`):** Integrada macro `FILES_DESIGN_ARCHIVE` con detección automática de layer por `Modelo`, rutas portables y `log_cambios.csv` en `EJES_ARCHD_DIR`.
   - **Hecho (`actualizar_planes.lava` `v1.0` + `visualizar_por_bloque.lava` `v2.6`):** Carga de `.arch_d` por `Modelo` o `-- TODOS --` mostrando los últimos `10` registros de `log_cambios.csv`.
   - Pendiente: Sumar importación de `.arch_d` para *Proyectos*, *Troyas* y *Rutas*.
3. **Reportes y resúmenes de inventario (cruce con `ejemplos/informacion/`):**
   - **Hecho:** Fechas `Start`/`Finish` de `CWH_TOTAL.csv` estandarizadas a `YYYY-MM-DD` (`18.385 / 18.386` filas actualizadas).
   - **Hecho:** Compilado `scripts/inventario_resumen_bloques.csv` (`617` filas: `332` en ambos, `11` solo Vulcan, `274` solo Plan) con `TON_RES`, `OZ_AU`, `OZ_AG`, `TON_ZN`, `METROS`, `TON_BE`, `TON_DR`, `TON_BE_DR`, `Start_Min`, `Finish_Max`, `Anios_Plan`. *(Nota: `CWH_TOTAL.csv` trae literal `#NULL!` en algunos bloques; evaluar mapear a `(SIN_BLOQUE)`.)*
   - Pendiente: Resumen mensual por `Modelo` / `Año` / `Mes` (`Mes_Filtro`) usando `CWH_TOTAL.csv` y/o los `REPORT MONTH *.csv` (mapeando por nombre de columna y separando las 4 secciones apiladas).
   - Pendiente: Auditoría de brechas (los `385` `Object_Name` de `inventario_objetos.csv` sin match en `CWH_TOTAL.csv`, y actividades planificadas `2026`/`2027` sin sólido/línea en el inventario).
   - Pendiente: Enriquecer `inventario_bloques.csv` con métricas clave para contexto en el visualizador (y revisar columnas duplicadas por case en `inventario_solidos.csv`).
4. **Centralizar tareas sobre `.arch_d` / diseño (`herramientas_diseno.lava`):** largo de polilíneas y pendientes, unir líneas (`megajoint.lava` reparado), limpiador de duplicados (port de `limpiador.py`) y auditoría de `(SIN_BLOQUE)`.
5. ~~**Ensamblar todos los módulos en `ayudante.lava`**~~ *(hecho en `v2.3` con GPAN + `compilar_gpan.bat` en `scripts/`)*.
6. ~~**Construir Configurador (`configurador_rutas.py` + `config_rutas.txt` + vínculos cortos OneDrive `mklink /J`)**~~ *(hecho en `scripts/configurador_rutas.py` `v1.2`, sin presets, integrado en `ayudante.lava` `v2.3` como opción 8).*
7. **Integrar Geología y Puntos CSV con filtro espacial XYZ en `visualizar_por_bloque.lava`:**
   - Exportar `Min_X..Max_Z` por bloque desde `generar_inventario.lava` en `inventario_bloques.csv`.
   - Al elegir un `Bloque` en `visualizar_por_bloque.lava`, ofrecer checkboxes opcionales para cargar **Geología (Canaletas/Sondajes)** vía `"Extents"` en `GEOL_DRILL_LOAD` y **Puntos CSV (`TARUGOS`, `Q_BARTON`)** filtrados espacialmente por las coordenadas XYZ del bloque.
8. **En pausa / Stand-by:**
   - `nuevo_sol.py` (ex `gem_updater.py`, ya movido a `scripts/`): futuras mejoras para versión genérica de actualización de sólidos (cavidades, estructuras, etc.) + lanzamiento desde `ayudante.lava`.
   - Pintar sólidos por Modelo / Bloque / Mes (`Year`, `Mes`).
   - `Bloques_Asociados` en el inventario.
   - ~~Limpieza menor en `ejemplos/` y `scripts/` (`launcher.py` duplicado, `ritmos.py`, zips, COBOL, demos, `LEEME.txt`).~~ *(eliminados)*
