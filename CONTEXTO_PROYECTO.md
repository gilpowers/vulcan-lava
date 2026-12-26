# Contexto y Estado del Proyecto `vulcan-lava` (`ayudante.lava`)

Documento de referencia para retomar el trabajo en nuevas conversaciones partiendo directamente desde el contenido de la carpeta.

## 1. Objetivo General
Construir **`ayudante.lava`**, una suite modular en **Lava (Perl de Maptek Vulcan)** para automatizar 3 pilares:
1. **Importación:** topografías `.dwg`, proyectos `.arch_d`, puntos/líneas (`Q_Barton`, `Tarugos`, `Troyas`, `Rutas`), datos de geología (Canaletas/Sondajes `.isis`) y cavidades/sólidos `.00t`.
2. **Visualización:** aislar objetos por `Modelo` y `Bloque` (Template `LP`, Atributo `Bloque`) cruzando un **inventario CSV** con sólidos `.00t`, cavidades (`MOD_CAV_LITE.tri`, margen `0 m` en XYZ) y topografías (`±10 m` desde `Base_Z`/`Techo_Z` de los sólidos `BE*`).
3. **Actualización y Control de Cambios:** subir `.arch_d` modificados a la red, respaldar la versión anterior con fecha (`backup/`), detectar `object_name` (`POLHED`) modificados y registrar `Bloque`, `Usuario` (`$ENV{USERNAME}`) y `Motivo` en `log_cambios.csv`, mostrándolo luego al importar modelos.

---

## 2. Estado Actual de `scripts/`
- `ayudante.lava` (`v2.2`): **ensamblado como producto (solo GPAN, botones directos)**. Menú principal con `Lava::Gpan` (`ayudante_paneles.cgp`), `txt_usuario` (`editbox readonly`), error controlado `"falta compilar, ejecute el script compilar_gpan.bat"`, y llamadas `do` por ruta relativa a los 6 módulos Lava y `launcher_gui.py`.
- `ayudante_paneles.gpan` (`v1.3`) + `compilar_gpan.bat`: especificación GPAN consolidada (`9` paneles, `subidor_modelo` en vez de `subidor_archivo`, menús cortos con botones directos y campos de solo lectura como `editbox readonly`) y compilador automático (`%VULCAN_EXE%\pc.exe` con fallback a `C:\Program Files\Maptek\Vulcan 12.0.1\bin\exe\pc.exe`).
- `visualizar_por_bloque.lava` (`v2.4`): **listo para probar en Vulcan (solo GPAN)**. Paneles `vis_modelo`, `vis_bloque` (`txt_modelo` readonly). Lee `inventario_*.csv`, permite elegir `Modelo`, `Bloque`, checkboxes (*Líneas*, *Sólidos*, *Cavidades*, *Topografías*) y checkbox *"Actualizar desde red antes de cargar"*. Usa `FILES_UNDER_REMALL` y `TRI_UTE_LOAD`.
- `generar_inventario.lava` (`v1.4`): **validado y ejecutado**. Genera `inventario_solidos.csv` (`3.817` filas, `83` cols con `Year`/`Mes`), `inventario_cavidades.csv` (`63` cavidades, reutilizable por defecto con checkbox opcional), `inventario_objetos.csv` (`5.261` líneas) e `inventario_bloques.csv` (`343` bloques unificados en mayúsculas con `uc`). *(Mantiene `Lava::Panel` porque lista checkboxes dinámicos según las layers cargadas en Vulcan.)*
- `topos_2027_r5.lava` (`v5.2`): **solo GPAN** (`topos_niveles` en **4 columnas**), checkboxes de los 39 niveles + *"Seleccionar todo"* y limpieza delta de `.00t` residuales (falta red para probar descarga DWG).
- `geologia_generico.lava` (`v1.4`): **solo GPAN** (`geol_menu` unificado con checkboxes `chk_canaletas`/`chk_sondajes` y botones verticales `Cargar` / `Actualizar y Cargar`, más `geol_bd` con `txt_info` readonly). Carga validada OK.
- `importar_csv_generico.lava` (`v1.4`): **solo GPAN** (`csv_perfil` con botones directos). Importador unificado (`TARUGOS`, `Q_BARTON`), soporte `config_rutas.txt` y validación previa de archivo.
- `subidor.lava` (`v2.0`): **solo GPAN** (`subidor_modelo`, `subidor_bloque`). Flujo: elegir `Modelo` → detectar automáticamente la layer cargada en Vulcan → elegir `Bloque` (desde `inventario_bloques.csv`) y `Motivo` → archivar con `FILES_DESIGN_ARCHIVE`, respaldar versión previa en `backup/` con `_YYYY-MM-DD[_vN]`, diff de `POLHED` y registro en `log_cambios.csv`.
- `launcher_gui.py` (`v2.1`): launcher Tkinter para scripts Python con selector de carpeta y `cwd=carpeta`.
- `launcher.py`: versión consola (solo texto) del launcher Python para ejecución rápida desde terminal.

---

## 3. Hallazgos Técnicos y Convenciones
- **Documentación oficial:** `documentacion/File_html/` contiene `File.chm` descompilado (`File/Lava/`, `File/Macro/`, `File/Python/`).
- **Atributos y Bloques válidos:** las líneas usan `BK_54` y los `.00t` usan `Bk_54`; siempre normalizar con `uc()`/`lc()`. Valores como `MIL_W` y `C&F` son bloques válidos; los vacíos quedan como `(SIN_BLOQUE)`.
- **Codificación de nombres (`Object_Name`):** sigue `<TIPO>_<NIVEL>_<DIRECCION>_<DIFERENCIADOR>_<VETA>_<SEGMENTO>` (ej. `DRIFT_1066_E_0_RAF2_1`). En `.00t`, `<TIPO>_<VETA>_<NIVEL>_<POS>_<ID>.00t` (ej. `BE_RAF2_1075_0000085_107.00t`).
- **Triangulaciones:** `vulcan::tri_attributes` lee atributos de `.00t`; `Triangulation` lee vértices (`point($i)`) para cajas XYZ; `FILES_UNDER_REMALL` limpia triangulaciones cargadas; `TRI_UTE_LOAD:<ruta1>;<ruta2>` las carga en lote.
- **Geología XYZ:** descartado el filtro por collares en `vulcan::isisdb` porque no representa la traza completa; se usará el parámetro `"Extents" => [[min_x, min_y, min_z], [max_x, max_y, max_z]]` en `GEOL_DRILL_LOAD`.
- **Clava:** Vulcan solo permite cifrar scripts Clava desde Maptek; no hay compilador abierto para usuarios.
- **Vínculos cortos OneDrive:** se implementarán en `configurador_rutas.py` (Tkinter) usando `cmd /c mklink /J` (no requiere permisos de Administrador).
- **Datos externos (`ejemplos/informacion/`):** `CWH_TOTAL.csv` (`18.386` filas, `71` cols, 9 modelos, ANSI/cp1252, fechas mixtas `YYYY-MM-DD`/`DD-MM-YY`) calza por `Activity Name` con `inventario_solidos.csv` (`3.817/3.817`, `100%`), `inventario_objetos.csv` (`4.876/5.261`, `92,7%`) y `inventario_bloques.csv` (`114/115` bloques únicos, `99,1%`). Los 9 `REPORT MONTH *.csv` traen 4 secciones apiladas (`Quantity`, `OZ_AU`, `OZ_AG`, `TON_ZN`); `REPORT MONTH MINA ESTE.csv` difiere en columnas (`SOPORTE` en vez de `RIESGO_GEO1`/`RIESGO_GEO2`/`TIPO DE RESERVA`). En `inventario_solidos.csv` existen columnas duplicadas por case (`Modelo`/`MODELO`, `RECATEGORY`/`recategory`).

---

## 4. Lista de Pendientes (por prioridad)
1. **Compilar `scripts/ayudante_paneles.gpan` y probar `ayudante.lava` (`v2.0`) en Vulcan** *(ejecutar `scripts/compilar_gpan.bat` para generar `ayudante_paneles.cgp` y probar cada módulo, incluido `visualizar_por_bloque.lava` `v2.2` con los `343` bloques).*
2. **[Próxima prioridad] Completar `subidor.lava` + mostrar `log_cambios.csv` en Lava:**
   - **Hecho (`v2.0`):** Integrada macro `FILES_DESIGN_ARCHIVE` (`archivar_layer_unica.lava`) con detección automática de layer por `Modelo`. *(Falta probar exportación directa en Vulcan tras recompilar `.cgp`.)*
   - Mostrar las últimas filas de `log_cambios.csv` en Lava al importar/actualizar modelos.
   - Sumar importación de `.arch_d` para *Proyectos*, *Troyas* y *Rutas*.
3. **Reportes y resúmenes de inventario (cruce con `ejemplos/informacion/`):**
   - **Hecho:** Fechas `Start`/`Finish` de `CWH_TOTAL.csv` estandarizadas a `YYYY-MM-DD` (`18.385 / 18.386` filas actualizadas).
   - **Hecho:** Compilado `scripts/inventario_resumen_bloques.csv` (`617` filas: `332` en ambos, `11` solo Vulcan, `274` solo Plan) con `TON_RES`, `OZ_AU`, `OZ_AG`, `TON_ZN`, `METROS`, `TON_BE`, `TON_DR`, `TON_BE_DR`, `Start_Min`, `Finish_Max`, `Anios_Plan`. *(Nota: `CWH_TOTAL.csv` trae literal `#NULL!` en algunos bloques; evaluar mapear a `(SIN_BLOQUE)`.)*
   - Pendiente: Resumen mensual por `Modelo` / `Año` / `Mes` (`Mes_Filtro`) usando `CWH_TOTAL.csv` y/o los `REPORT MONTH *.csv` (mapeando por nombre de columna y separando las 4 secciones apiladas).
   - Pendiente: Auditoría de brechas (los `385` `Object_Name` de `inventario_objetos.csv` sin match en `CWH_TOTAL.csv`, y actividades planificadas `2026`/`2027` sin sólido/línea en el inventario).
   - Pendiente: Enriquecer `inventario_bloques.csv` con métricas clave para contexto en el visualizador (y revisar columnas duplicadas por case en `inventario_solidos.csv`).
4. **Centralizar tareas sobre `.arch_d` / diseño (`herramientas_diseno.lava`):** largo de polilíneas y pendientes, unir líneas (`megajoint.lava` reparado), limpiador de duplicados (port de `limpiador.py`) y auditoría de `(SIN_BLOQUE)`.
5. ~~**Ensamblar todos los módulos en `ayudante.lava`**~~ *(hecho en `v2.0` con GPAN + `compilar_gpan.bat` en `scripts/`)*.
6. **Construir Configurador (`configurador_rutas.py` + `config_rutas.txt` + vínculos cortos OneDrive `mklink /J`)**.
7. **Integrar Geología y Puntos CSV con filtro espacial XYZ en `visualizar_por_bloque.lava`:**
   - Exportar `Min_X..Max_Z` por bloque desde `generar_inventario.lava` en `inventario_bloques.csv`.
   - Al elegir un `Bloque` en `visualizar_por_bloque.lava`, ofrecer checkboxes opcionales para cargar **Geología (Canaletas/Sondajes)** vía `"Extents"` en `GEOL_DRILL_LOAD` y **Puntos CSV (`TARUGOS`, `Q_BARTON`)** filtrados espacialmente por las coordenadas XYZ del bloque.
8. **En pausa / Stand-by:**
   - `gem_updater.py` (funciona bien; futuras mejoras + lanzamiento desde `ayudante.lava`).
   - Pintar sólidos por Modelo / Bloque / Mes (`Year`, `Mes`).
   - `Bloques_Asociados` en el inventario.
   - ~~Limpieza menor en `ejemplos/` y `scripts/` (`launcher.py` duplicado, `ritmos.py`, zips, COBOL, demos, `LEEME.txt`).~~ *(eliminados)*
