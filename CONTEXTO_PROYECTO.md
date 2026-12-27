# Contexto y Estado del Proyecto `vulcan-lava` (`ayudante.lava`)

Documento de referencia para retomar el trabajo en nuevas conversaciones partiendo directamente desde el contenido de la carpeta.

## 1. Objetivo General y Filosofía Operativa
Construir **`ayudante.lava`**, una suite modular en **Lava (Perl de Maptek Vulcan)** regida por 3 bloques y una regla estricta de seguridad sobre la red:
1. **Bloque `Visualizar` (Solo local / nunca modifica la red):** importar topografías `.dwg`, cargar planes `.arch_d`, puntos/líneas (`Q_Barton`, `Tarugos`, `Troyas`, `Rutas`), Geología (Canaletas/Sondajes `.isis`) y visualizar por `Modelo`/`Bloque` (`SOLIDOS_LOCAL`, `CAVIDADES_LOCAL`, cortes, reportes y filtro espacial). Si actualiza desde red, solo copia hacia local.
2. **Bloque `Crear` (Modifica en la red → SIEMPRE con LOG):** toda operación que escriba en red debe respaldar y registrar trazabilidad (`Usuario`, `Fecha`, `Modelo`, `Bloque`, `Motivo`, `Cambios`):
   - `Generar / Actualizar Inventario`
   - `Subir un Diseno` (`.arch_d` + `backup/` + diff `POLHED` + `log_cambios.csv`)
   - **Futuro `Crear Plan` (exportar sólidos `.00t` y líneas `.arch_d`):** incorporará en los sólidos `.00t` los atributos de conciliación temporal **`Mes_Budget`**, **`Mes_FC`** y **`Mes_Trimestral`** para facilitar la conciliación entre planes directamente en Vulcan y en los inventarios CSV.
3. **Bloque `Configurar`:** vinculación de rutas red/local (`config_rutas.txt`), vínculos simbólicos `mklink /J` y sincronización de `rutas.txt`.

---

## 2. Estado Actual de `scripts/` y `scripts/data/`
- **En `scripts/` (raíz del producto):**
  - `ayudante.lava` (`v3.6`): **único `.lava` en la raíz**. Menú principal (`1..6`, solo GPAN) que invoca los módulos de `scripts/data/` (incluido `configurador_rutas.lava` en opción `6`); `nuevo_sol` se ejecuta únicamente desde Windows (`updater-ninja.bat` / `launcher.bat`).
  - `compilar_gpan.bat`: compila `scripts/data/ayudante_paneles.gpan` → `scripts/data/ayudante_paneles.cgp` usando `pc.exe`.
  - `nuevo_sol.py` (`v1.3`) + `rutas.txt` + `updater-ninja.bat`: sincronizador de sólidos ejecutado desde Windows (busca Python 3.7+ automáticamente, log `nuevo_sol.log` y filtro CLI `--modelo <NOMBRE>`).
  - `launcher_gui.py` (`v2.1`), `launcher.py` + `launcher.bat`: lanzadores gráfico y consola para scripts Python.
  - `limites_minas.lava` (`v1.4`) y `limites_bloques.lava` (`v1.1`): scripts independientes para dibujar en cota `Z=2500` los polígonos cerrados (`$t=1` Draw to, `line=(espesor-1)*10+1`, `pattern(0)`, texto vectorial `font(10)` + `TXT_NEW`) por mina (rectángulo rotado OBB 2D) y por bloque (color y espesor `1..5` según `OZ_AU`, `Object Name = Nombre_Amistoso`, `Description`, `Value = OZ_AU`, `Group = Modelo`).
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

- **Estándar de atributos limpios en `.00t` para Corto Plazo (futuro `Generar Plan`, validado sobre `3.817` sólidos de `inventario_solidos.csv`):**
  - **Identificación:** `MODELO`, `BLOQUE` *(nota: `Mina_Este` viene sin `BLOQUE` en los `.00t` actuales)*, `VETA`, `METODO` (`BE`/`DR`), `TIPO` (`SLS`/`LE`), `CALIDAD` (`MINERAL`/`MARGINAL`, 100% en 9/9 modelos; `MATERIAL` es duplicado solo de `Mina_Este`), `RECATEGORY` (`1/2/3`, certeza geológica).
  - **Geometría estandarizada:** `NIVEL` (piso `Z_min`), `TECHO` (`Z_max` — corrige que `BE` traía `Z_max` y `DR` traía `Z_min`), `SAVGWID` (ancho medio real, 94% en 9/9 modelos; `POTENCIA_MEDIA` es constante `1` solo en `Mina_Este`), `SHEIGHT` (altura, 94% en 9/9).
  - **Reservas y Leyes:** `TON_RES` (100% en 9/9; `TONNES` es duplicado solo de `Mina_Este`), `AU_RES`, `AG_RES`, `ZN_RES`, `NSR` (+ `OZ_AU` calculado).
  - **Alertas / Riesgo (si aplican):** `RIESGO_GEO1`, `RIESGO_GEO2`, `CONDICION`.
  - **Conciliación de planes (nuevos):** `MES_BUDGET`, `MES_FC`, `MES_TRIMESTRAL`.
  - **Descartados para Corto Plazo:** `AG_1..4`, `AU_1..4`, `TON_1..4`, `ZN_1..4`, `Aux 1..5`, `PASS*`, `VGSKEY` (solo Gantt), duplicados por case y atributos 1/9 exclusivos de `Mina_Este`.
- **Dibujo de polígonos y texto en Vulcan Lava (`Lava::Obj`):**
  - En `$coords->i($idx, $x, $y, $z, $w, $t)`: vértice `0` usa `$t = 0` (`Move to`), vértices `1..N` usan `$t = 1` (`Draw to`) y repetir vértice `0` al final para cierre visual.
  - Estilo y espesor de línea: `$poly->line(($espesor - 1) * 10)` (columna `0` = línea sólida, espesores `1..10` → `0, 10, 20, 30, 40, ...`) y `$poly->pattern(0)` (sin relleno).
  - Paleta estándar Vulcan (`alh.scd`, grilla `16×16` base `1`): `1`=Verde, `2`=Cyan, `3`=Azul, `4`=Magenta, `5`=Rojo, `6`=Naranjo, `7`=Amarillo, `23`=Celeste, `29`=Gris oscuro, `30`=Gris medio, `32`=Blanco. El archivo `<proj>.scd` es texto plano (`BEGIN$DEF BLOCK_COLOUR` / `BEGIN$TAB <LEYENDA>` con tripletas `Colour, From, To` + `GELT`/`GTLE`), por lo que podemos leer o crear leyendas directamente desde Lava.
  - Texto vectorial visible (`Lava::Obj("text")`): requiere `$txt->control("TXT_NEW")`, `$txt->text()->font(10)`, `height($m)` y `i(0, $texto)`.

---

## 4. Lista de Pendientes (por prioridad)
1. **Validar en Vulcan los scripts actualizados:**
   - `generar_inventario.lava` (`v1.8` para poblar `Min_X..Max_Z`) y `visualizar_por_bloque.lava` (`v2.15`: cortes automáticos, reporte `mmm-yy` con `Oz Au Tot`/Ley/Oz por metro, Geología `±50 m` y cavidades desmarcadas).
   - `limites_minas.lava` (`v1.4`) y `limites_bloques.lava` (`v1.1`) con líneas conectadas, línea sólida/espesores y texto vectorial.
2. **Integrar generación de polígonos de minas/bloques en `generar_inventario.lava`:** que "Importar Plan Oficial a local" pueda generar automáticamente las layers de referencia (minas y bloques por importancia de `Oz Au`) junto a los CSV.
3. **Completar importaciones adicionales de `.arch_d`:** sumar importación para *Proyectos*, *Troyas* y *Rutas* *(Subidor `v2.5` y Actualizar Planes `v1.3` ya validados OK)*.
4. **Integrar Puntos CSV (`TARUGOS`, `Q_BARTON`) con filtro espacial XYZ en `visualizar_por_bloque.lava`** *(Geología Canaletas/Sondajes `±50 m` y `Min_X..Max_Z` ya implementados).*
5. **Auditoría de brechas del inventario (`CWH_TOTAL.csv`):** revisar los `385` objetos sin match en `CWH_TOTAL.csv`, `Mina_Este` sin `BLOQUE` en `.00t`, y actividades `2026`/`2027` sin respaldo en inventario.
6. **Centralizar tareas sobre `.arch_d` / diseño (`herramientas_diseno.lava`):** largo de polilíneas y pendientes, unir líneas (`megajoint.lava` reparado), limpiador de duplicados (port de `limpiador.py`) y auditoría de `(SIN_BLOQUE)`.
7. **Futuro módulo `Generar Plan` (en bloque `Crear`, con LOG en red):** exportar set limpio de sólidos `.00t` y líneas `.arch_d` para **Corto Plazo** con el esquema estandarizado (incluyendo `NIVEL`/`TECHO` normalizados y atributos `MES_BUDGET`, `MES_FC`, `MES_TRIMESTRAL`).
8. **Futuro fork / rama `multi-plan`:** arquitectura de 3 slots fijos (`BUDGET`, `FORECAST`, `TRIMESTRAL`) y comparador mensual CSV + 3D en Vulcan manteniendo `main` como versión estable.
9. **En pausa / Stand-by:**
   - `nuevo_sol.py` (`v1.3`, ejecutado desde Windows vía `updater-ninja.bat` / `launcher.bat`): futuras mejoras para versión genérica de actualización de sólidos.
   - Pintar sólidos por Modelo / Bloque / Mes (`Year`, `Mes`).
   - `Bloques_Asociados` en el inventario.
