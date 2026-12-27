# Contexto y Estado del Proyecto `vulcan-lava` — **`SuperSeba`** (`v1.3`)

Documento maestro para retomar el desarrollo en **Antigravity Web** o en cualquier sesión nueva partiendo directamente desde GitHub (`https://github.com/gilpowers/vulcan-lava`).

---

## 1. Filosofía Operativa y Bloques de `SuperSeba`
`SuperSeba` (`scripts/ayudante.lava`) opera con **3 bloques ordenados** (`Configurar → Visualizar → Crear`), botones sin números y una regla estricta sobre la red:

1. **Bloque `Configurar`:**
   - **`Configurador de Rutas (Multi-Plan)`** (`configurador_rutas.lava` `v3.2`): incluye botón **`Bienvenida`** (`cfg_bienvenida`) que crea automáticamente el árbol local completo desde una carpeta base (`geo\01_BD_CANALETAS`, `geo\02_BD_SONDAJES`, `geo\08_ESTRUCTURAS_MAYORES`, `cavidades\`, `planes\<BUDGET|FORECAST|TRIMESTRAL>\`) y auto-detecta rutas en red desde carpetas base (`01.Plan_Entregables`). Separa Rutas Globales (incluyendo `ESTRUCTURAS_RED/LOCAL` y `CAVIDADES_AVANCES_RED`) de los 3 slots fijos (`BUDGET`, `FORECAST`, `TRIMESTRAL`), con soporte `.7z`/`.zip` en sólidos red y `.xlsx`/`.csv` en CWH.
   - **`Importar Plan (Generar Inventario)`** (`generar_inventario.lava` `v3.0`): flujo en **2 paneles GPAN** (`imp_plan_menu` elegir plan → `imp_plan_opts` checkboxes independientes: *Importar ejes `.arch_d`*, *Importar sólidos `.7z/.zip/carpeta` Red→Local*, *Importar CWH `.csv/.xlsx` hoja `BD`*, *Crear inventario* y **`Crear layer resumen del plan`** `RESUMEN_<PLAN>`). Sin `Lava::Show()` ni barras de progreso (aviso de proceso largo + `importar_plan.log`).
2. **Bloque `Visualizar` (Solo local — NUNCA modifica la red):**
   - **`Actualizar desde la Red`** (`act_red_menu`): Topografías DWG (`topos_2027_r5.lava`), **Plan en Curso - Trimestral** (`actualizar_planes.lava` `v1.4`), **Cavidades `.00t`** (`actualizar_cavidades.lava` `v1.2`: filtra estrictamente carpetas de modelos válidos sin subcarpetas, checkboxes separados para descarga vs inventario incremental, sin barras de progreso), y 2 botones directos para **Puntos CSV: Tarugos** y **Q_Barton** (`importar_csv_generico.lava`).
   - **`Geologia (Canaletas y Sondajes)`** (`geologia_generico.lava` `v1.5`, validado OK).
   - **`Visualizar Bloque (Inventario)`** (`visualizar_por_bloque.lava` `v2.16`): 100% local por defecto, selector por `Nombre_Amistoso`, auto-carga de layer del modelo desde DGD, carga en lote de topos sin diálogos, informe mensual en consola (`mmm-yy`, *Desarrollo → Preparación → Bench*, `Oz Au Tot`, **Ley Au g/t** y **Oz Au / metro**), **cortes automáticos `VIEW_SEC_CREATE`** (`Planta Z` y `Longitudinal 2 puntos`), **Geología `±50 m`** (`GEOL_DRILL_LOAD` `restrict=1`), cavidades desmarcadas por defecto y **búsqueda on-demand de cavidades abiertas/avances** (`CAVIDADES_AVANCES_RED` → `%TEMP%\SuperSeba_Avances\`, filtrando `<Año>/<Mes>/*.00t` por Veta + Nivel `±15 m`).
   - *Futuro:* **`Comparar Planes (Budget / Forecast / Trimestral)`** (panel `fut_comparar`).
3. **Bloque `Crear` (Escribe en la red / BD compartida — SIEMPRE con LOG):**
   - **`Modificar un Diseno`** (`subidor.lava` `v2.5`, validado OK): archiva `.arch_d` vía `FILES_DESIGN_ARCHIVE` (`ignore`), diff `POLHED`, respaldo en `backup/` y registro en `log_cambios.csv`.
   - *Futuro:* **`Cepedeitor (Auditar Bloques)`** (`fut_cepedeitor`), **`Onimus Prime (Asociacion Geologica)`** (`fut_onimus`), **`NailBox (Revision Geomecanica)`** (`fut_nailbox`), **`Alvarito (Generar Plan)`** (`fut_alvarito`).

---

## 2. Distribución, Compilación y Versión Oficial de Vulcan
- **Versión oficial en entorno laboral:** **Maptek Vulcan 11** (compatible también con Vulcan 12). Todos los scripts `.lava`, `.gpan` y compilaciones `.cgp` deben validarse y compilarse con `pc.exe` de **Vulcan 11**.
- **En Antigravity Web (nube):** editar y versionar libremente todos los `.lava`, `.gpan`, `.bat` y `.md` (repositorio público `gilpowers/vulcan-lava`, sin rutas corporativas ni fallbacks a `red_simulada`).
- **En PC laboral con Maptek Vulcan 11 (sin Git):** ejecutar **`scripts\actualizar_superseba.bat`** (baja `main` vía PowerShell sin token, conserva `config_rutas.txt`/logs/`planes/`, compila `ayudante_paneles.gpan` (`v1.20`) → `.cgp` con `pc.exe` de Vulcan 11 y genera `SuperSeba_dist.zip`; también acepta arrastrar un `.zip`). Para empaquetado offline usar **`scripts\publicar.bat`**.
- **Tags en GitHub:** `v1.0-estable`, `v1.2`, `v1.3`.

---

## 3. Hallazgos Técnicos y Convenciones Verificadas
- **Documentación oficial en GitHub:** `documentacion/File_html/File/` (`Lava/`, `Macro/`, `Python/`) y `documentacion/View_html/View/CreateSection.htm`.
- **Archivos estándar Vulcan recomendados para compartir entre proyectos:** `<proj>.scd` (paleta/leyendas), templates de atributos (`LP`), `*.sdf.spec` (vistas/cortes), `<proj>.pcd` (símbolos/primitivas) y specs de importación (`*.spec`/`*.icf`).
- **Regla crítica Vulcan 11 (`Lava::Show`):** **NUNCA usar `Lava::Show()` con el símbolo `%`** (Vulcan 11 lo interpreta internamente como cadena `printf` de C y cierra Envisage en seco sin error). Priorizar estabilidad sin barras de progreso visibles: mostrar aviso previo en panel + log silencioso en disco con autoflush.
- **GPAN en Vulcan 11 (versión oficial laboral) / 12:**
  - Usar siempre **paneles planos** (evitar `notebook`/`tab`, cuyos controles retornan vacío en `get_string`).
  - Botones apilados en bloque requieren `inplace_buttons = true;`.
  - Campos dinámicos de solo lectura usan `editbox` con `readonly = true;`; párrafos informativos estáticos usan `statictext` con `wrap = true; width = ...; height = ...;` (paneles `fut_*` con `height = 175`).
  - Deshabilitar botones dinámicamente: `enable = "$(txt_info_budget)!Sin configurar";` (sin cajas ocultas).
- **Dibujo de polígonos y texto en Lava (`Lava::Obj`):**
  - Coordenadas: `$coords->i(0, $x0, $y0, $z, 0, 0)` (`Move to`), vértices `1..N` con `$t = 1` (`Draw to`) y repetir vértice `0` al final para cierre visual.
  - Estilo y espesor de línea: `($espesor - 1) * 10 + $estilo` (`estilo 0` = columna 1 sólida: `0, 10, 20, 30, 40`; `estilo 1` = columna 2 punteada: `1, 11, 21, 31, 41`), `$poly->pattern(0)` (sin relleno).
  - Texto Arial sólido horizontal: `control("TXT_NEW")`, `font(44)`, `size(3)`, `scale(10)`, `angle(0.0)` (`angle()` recibe **radianes**).
  - Paleta estándar Vulcan (`alh.scd`, grilla `16×16` base `1`): `1`=Verde, `2`=Cyan, `3`=Azul, `4`=Magenta, `5`=Rojo, `6`=Naranjo, `7`=Amarillo, `17`=Vainilla/Ocre apagado (visible en fondo gris, blanco y negro), `23`=Celeste, `29`=Gris oscuro, `32`=Blanco, `219`=Negro.
  - `<proj>.scd` es texto plano (`BEGIN$DEF BLOCK_COLOUR` / `BEGIN$TAB <LEYENDA>` con tripletas `Colour, From, To` + `GELT`/`GTLE`).
- **Estructura entrega Plan LP (`ejemplos/lista_budget.txt`):** `<Plan>\01.Plan_Entregables\` → `5-Plan Minero Detalle_Sector\Detalle_CWH\CWH_PLAN_<plan>.xlsx`, `6-Ejes\*.arch_d`, `7-Solidos\Solidos_Oficiales_<plan>.tri.7z`.
- **Estándar de atributos limpios en `.00t` para Corto Plazo (`Alvarito`, validado sobre `3.817` sólidos):**
  - *Identificación:* `MODELO`, `BLOQUE` *(nota: `Mina_Este` viene sin `BLOQUE` en los `.00t`)*, `VETA`, `METODO` (`BE`/`DR`), `TIPO` (`SLS`/`LE`), `CALIDAD` (`MINERAL`/`MARGINAL`), `RECATEGORY` (`1/2/3`).
  - *Geometría:* `NIVEL` (piso `Z_min`), `TECHO` (`Z_max`), `SAVGWID` (ancho medio real, 94% en 9/9; `POTENCIA_MEDIA` es constante `1` solo en `Mina_Este`), `SHEIGHT`.
  - *Reservas / Leyes:* `TON_RES` (100% en 9/9; `TONNES` solo `Mina_Este`), `AU_RES`, `AG_RES`, `ZN_RES`, `NSR`, `OZ_AU`.
  - *Alertas:* `RIESGO_GEO1`, `RIESGO_GEO2`, `CONDICION`.
  - *Conciliación y comunicación:* `MES_BUDGET`, `MES_FC`, `MES_TRIMESTRAL`, `COMENTARIO_MP`.
  - *Descartados:* `AG/AU/TON/ZN_1..4`, `Aux 1..5`, `PASS*`, `VGSKEY`, duplicados por case y atributos 1/9 de `Mina_Este`.
- **Reglas de codificación y compatibilidad:** todos los módulos en `scripts/ayudante.data/*.lava` terminan en `1;`; `ayudante.lava` limpia `$! = 0; $@ = "";` antes de `do $ruta`; mantener `SetActiveWindow("PRIMARY")` en `actualizar_planes.lava`.

---

## 4. Lista de Pendientes (Hoja de Ruta)
1. **Validar `v1.3` en Maptek Vulcan 11:** actualizar con `actualizar_superseba.bat`, probar `Bienvenida` (árbol local + auto-detección `01.Plan_Entregables`), `Importar Plan` (2 paneles, `.arch_d`, `.7z`/`.zip`, `.xlsx` hoja `BD`, inventario y layer `RESUMEN_<PLAN>`), `Visualizar Bloque`, `Actualizar Cavidades` (solo modelos válidos sin subcarpetas) y paneles `fut_*` ampliados.
2. **Multi-Plan en `Visualizar Bloque` y `Comparar Planes`:** permitir elegir qué plan importado (`BUDGET` / `FORECAST` / `TRIMESTRAL`) visualizar desde `ayudante.data/planes/<SLOT>/` e implementar el comparador mensual tabular + 3D.
3. **`Cepedeitor (Auditar Bloques)`:** recorredor interactivo de objetos `(SIN_BLOQUE)` (incl. `Mina_Este`) + herramientas de diseño (`megajoint`, largos/pendientes, `limpiador.py`).
4. **`Onimus Prime (Asociacion Geologica)` y `NailBox (Revision Geomecanica)`:** curaduría por bloque guardada en CSV compartido + integración con `Visualizar Bloque` (incluyendo Puntos CSV `TARUGOS`/`Q_BARTON` filtrados por XYZ y `08_ESTRUCTURAS_MAYORES`).
5. **`Alvarito (Generar Plan)`:** emisión de sólidos `.00t` y líneas `.arch_d` limpios para Corto Plazo con atributos estandarizados (`NIVEL`/`TECHO`, `MES_BUDGET`/`MES_FC`/`MES_TRIMESTRAL`, `COMENTARIO_MP`), pintado según leyenda `alh.scd` y LOG en red.
6. **Importaciones adicionales:** `.arch_d` de *Proyectos*, *Troyas* y *Rutas*, y sincronización opcional de estándares Vulcan (`.scd`, `.pcd`, `.sdf.spec`).
