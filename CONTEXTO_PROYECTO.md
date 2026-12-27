# Contexto y Estado del Proyecto `vulcan-lava` (`ayudante.lava`)

Documento de referencia para retomar el trabajo en nuevas conversaciones partiendo directamente desde el contenido de la carpeta.

## 1. Objetivo General y Filosofía Operativa (`SuperSeba`)
Construir **`SuperSeba`** (`scripts/ayudante.lava`), una suite modular en **Lava (Perl de Maptek Vulcan)** regida por 3 bloques y una regla estricta de seguridad sobre la red:
1. **Bloque `Visualizar` (Solo local / nunca modifica la red):** `Actualizar desde la Red`, `Geologia`, `Visualizar Bloque` y futuro `Comparar Planes` (`BUDGET` / `FORECAST` / `TRIMESTRAL`). Si actualiza desde red, solo copia hacia local.
2. **Bloque `Crear` (Modifica en la red / BD compartida → SIEMPRE con LOG):**
   - `Modificar un Diseno` (`subidor.lava`: `.arch_d` + `backup/` + diff `POLHED` + `log_cambios.csv`)
   - **Futuro `Cepedeitor` (Auditar Bloques):** recorredor interactivo de objetos `(SIN_BLOQUE)` + herramientas de diseño (largos/pendientes, `megajoint`, duplicados).
   - **Futuro `Onimus Prime` (Asociación Geológica):** curaduría geológica por bloque (sondajes, canaletas, sólidos `.00t` de vetas/fallas/diques/filones y cavidades) guardada en CSV compartido.
   - **Futuro `NailBox` (Asociación Geomecánica):** curaduría geomecánica por bloque (`Q_Barton`, `Tarugos`, riesgo/fortificación/zonas) guardada en CSV compartido.
   - **Futuro `Alvarito` (Generar Plan — Corto Plazo + Pintar + Log):** exportar sólidos `.00t` y líneas `.arch_d` con atributos limpios (`NIVEL`/`TECHO`, `MES_BUDGET`, `MES_FC`, `MES_TRIMESTRAL`) y pintado por mes/bloque/ley (`alh.scd`).
3. **Bloque `Configurar`:** `Configurador de Rutas` (Multi-Plan `v3.0`, `mklink /J`, `rutas.txt`) e `Importar Plan (Generar Inventario)` (`v2.1`, carpetas `scripts/data/planes/<SLOT>/`, prioridad a `CAVIDADES_LOCAL\inventario_cavidades.csv` + layer unificada `LIMITES_<PLAN>`).
   - **Nuevo `actualizar_cavidades.lava` (`v1.0`):** port 100% nativo en Lava de `nuevo_sol.py` (parser de fechas español con tolerancia Levenshtein `>= 0.75`, descarga unidireccional Servidor → Local, `backup/`, `nuevo_sol.log`, progreso en consola e inventario geométrico incremental en `CAVIDADES_LOCAL\inventario_cavidades.csv`).

---

## 2. Estado Actual de `scripts/` y `scripts/ayudante.data/`
- **En `scripts/` (raíz del producto):**
  - `ayudante.lava` (`v3.9`): **único `.lava` orquestador en la raíz** (`SuperSeba`). Bloques `Configurar → Visualizar → Crear`, botones sin números, 5 paneles futuros limpios (`statictext`: `Comparar Planes`, `Cepedeitor`, `Onimus Prime`, `NailBox (Revision Geomecanica)`, `Alvarito (Generar Plan)`), botones directos `Tarugos`/`Q_Barton` y `Cavidades .00t` en `Actualizar desde la Red`.
  - `publicar.bat`: compila `scripts/ayudante.data/ayudante_paneles.gpan` → `.cgp` y genera `SuperSeba_dist.zip` limpio para distribución (solo producto, sin `config_rutas.txt`, logs ni inventarios).
  - `limites_minas.lava` (`v1.6`) y `limites_bloques.lava` (`v1.4`): scripts independientes para dibujar límites en cota `Z=2500` (+ `Min_Z`/`Max_Z` en bloques).
- **En `scripts/ayudante.data/` (módulos `.lava`, paneles GPAN e inventarios CSV):**
  - `ayudante_paneles.gpan` (`v1.19`) + `ayudante_paneles.cgp`: especificación GPAN consolidada.
  - `configurador_rutas.lava` (`v3.1`): configurador multi-plan (`BUDGET`, `FORECAST`, `TRIMESTRAL`), `CAVIDADES_AVANCES_RED` y creación automática (`mkpath`) de carpetas locales en PC nuevo.
  - `generar_inventario.lava` (`v2.2`): `Importar Plan (Generar Inventario)` multi-plan con botones deshabilitados si falta configurar (`enable = "$(txt_info_*)!Sin configurar"`), carpetas `planes/<SLOT>/`, progreso en consola y layer unificada `LIMITES_<PLAN>`.
  - `actualizar_cavidades.lava` (`v1.1`): port nativo en Lava de `nuevo_sol.py` **sin Python ni `rutas.txt`**, sincronización unidireccional Servidor → Local por fecha (Levenshtein `>= 0.75`), progreso en consola e inventario geométrico incremental `CAVIDADES_LOCAL\inventario_cavidades.csv`.
  - `actualizar_planes.lava` (`v1.4`): actualiza Plan en Curso (`TRIM_EJES_RED` / `TRIM_SOLIDOS_RED` → `TRIM_SOLIDOS_LOCAL`) + últimos 10 registros de `log_cambios.csv`.
  - `visualizar_por_bloque.lava` (`v2.16`): 100% local por defecto, `Nombre_Amistoso`, cortes automáticos (`Planta`/`Longitudinal`), Geología `±50 m`, reporte `mmm-yy` con `Oz Au Tot` + Ley Au + Oz/m, y **búsqueda on-demand de cavidades abiertas/avances** (`CAVIDADES_AVANCES_RED` → `%TEMP%\SuperSeba_Avances\`).
  - `importar_csv_generico.lava` (`v1.7`): invocación directa desde `act_red_menu` (`Tarugos` / `Q_Barton`).
  - `topos_2027_r5.lava` (`v5.3`), `geologia_generico.lava` (`v1.5`), `subidor.lava` (`v2.5`).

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
