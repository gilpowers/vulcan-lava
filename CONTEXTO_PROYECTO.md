# Contexto y Estado del Proyecto `vulcan-lava` — **`SuperSeba`** (`v1.2`)

Documento maestro para retomar el desarrollo en **Antigravity Web** o en cualquier sesión nueva partiendo directamente desde GitHub (`https://github.com/gilpowers/vulcan-lava`).

---

## 1. Filosofía Operativa y Bloques de `SuperSeba`
`SuperSeba` (`scripts/ayudante.lava`) opera con **3 bloques ordenados** (`Configurar → Visualizar → Crear`), botones sin números y una regla estricta sobre la red:

1. **Bloque `Configurar`:**
   - **`Configurador de Rutas (Multi-Plan)`** (`configurador_rutas.lava` `v3.1`): separa **Rutas Globales** (Topos DWG, Cavidades Mensuales Red/Local, `CAVIDADES_AVANCES_RED`, Tarugos, Q_Barton, Geología `1) Canaletas / 2) Sondajes` Red/Local, Vínculos `mklink /J`) de los **3 slots fijos de Plan** (`BUDGET` anual solo lectura, `FORECAST` trimestral LP solo lectura, `TRIMESTRAL` MP local + red para publicación). Crea automáticamente carpetas locales (`mkpath`) en PC limpio.
   - **`Importar Plan (Generar Inventario)`** (`generar_inventario.lava` `v2.2`): importa un plan configurado a `scripts/ayudante.data/planes/<SLOT>/` (botones grisados automáticamente vía `enable = "$(txt_info_*)!Sin configurar"`), genera todos los CSV + `reportes_bloques/`, `plan_meta.txt`, progreso old-school en consola y la **layer unificada `LIMITES_<PLAN>`** (perímetros de minas sólidos OBB + cajas de bloques punteadas en 3 cotas).
2. **Bloque `Visualizar` (Solo local — NUNCA modifica la red):**
   - **`Actualizar desde la Red`** (`act_red_menu`): Topografías DWG (`topos_2027_r5.lava`), **Plan en Curso - Trimestral** (`actualizar_planes.lava` `v1.4`), **Cavidades `.00t`** (`actualizar_cavidades.lava` `v1.1`, port 100% nativo en Lava de `nuevo_sol` sin Python ni `rutas.txt`, con inventario geométrico incremental `CAVIDADES_LOCAL\inventario_cavidades.csv` y progreso en consola), y 2 botones directos para **Puntos CSV: Tarugos** y **Q_Barton** (`importar_csv_generico.lava` `v1.7`).
   - **`Geologia (Canaletas y Sondajes)`** (`geologia_generico.lava` `v1.5`, validado OK).
   - **`Visualizar Bloque (Inventario)`** (`visualizar_por_bloque.lava` `v2.16`): 100% local por defecto, selector por `Nombre_Amistoso`, auto-carga de layer del modelo desde DGD, carga en lote de topos sin diálogos, informe mensual en consola (`mmm-yy`, *Desarrollo → Preparación → Bench*, `Oz Au Tot`, **Ley Au g/t** y **Oz Au / metro**), **cortes automáticos `VIEW_SEC_CREATE`** (`Planta Z` y `Longitudinal 2 puntos`), **Geología `±50 m`** (`GEOL_DRILL_LOAD` `restrict=1`), cavidades desmarcadas por defecto y **búsqueda on-demand de cavidades abiertas/avances** (`CAVIDADES_AVANCES_RED` → `%TEMP%\SuperSeba_Avances\`, filtrando `<Año>/<Mes>/*.00t` por Veta + Nivel `±15 m`).
   - *Futuro:* **`Comparar Planes (Budget / Forecast / Trimestral)`** (panel `fut_comparar`): comparación mensual tabular (deltas de metros, ton, Oz Au, Ley g/t, bloques nuevos/postergados/adelantados) + superposición 3D en Vulcan.
3. **Bloque `Crear` (Escribe en la red / BD compartida — SIEMPRE con LOG):**
   - **`Modificar un Diseno`** (`subidor.lava` `v2.5`, validado OK): archiva `.arch_d` vía `FILES_DESIGN_ARCHIVE` (`ignore`), diff `POLHED`, respaldo en `backup/` y registro en `log_cambios.csv`.
   - *Futuro:* **`Cepedeitor (Auditar Bloques)`** (panel `fut_cepedeitor`): recorredor interactivo de objetos `(SIN_BLOQUE)` (incluido `Mina_Este`) + herramientas de diseño (largos/pendientes, `megajoint`, limpiador de duplicados).
   - *Futuro:* **`Onimus Prime (Asociacion Geologica)`** (panel `fut_onimus`): curaduría geológica por bloque (sondajes, canaletas, sólidos `.00t` de vetas/fallas/diques/filones y cavidades) guardada en CSV compartido para que `Visualizar Bloque` cargue lo validado por Geología.
   - *Futuro:* **`NailBox (Revision Geomecanica)`** (panel `fut_nailbox`): revisión geomecánica por bloque (`Q_Barton`, `Tarugos`, riesgo/estabilidad/fortificación) guardada en CSV compartido.
   - *Futuro:* **`Alvarito (Generar Plan)`** (panel `fut_alvarito`): publica sólidos `.00t` y líneas `.arch_d` limpios para Corto Plazo, todo pintado según leyenda elegida (`alh.scd`: Mes, Bloque o Ley), atributos estandarizados (`NIVEL`/`TECHO`, `MES_BUDGET`, `MES_FC`, `MES_TRIMESTRAL`, **`COMENTARIO_MP`**) y LOG de emisión en red.

---

## 2. Distribución, Compilación y Versión Oficial de Vulcan
- **Versión oficial en entorno laboral:** **Maptek Vulcan 11** (compatible también con Vulcan 12). Todos los scripts `.lava`, `.gpan` y compilaciones `.cgp` deben validarse y compilarse con `pc.exe` de **Vulcan 11**.
- **En Antigravity Web (nube):** editar y versionar libremente todos los `.lava`, `.gpan`, `.bat` y `.md` (repositorio público `gilpowers/vulcan-lava`).
- **En PC laboral con Maptek Vulcan 11 (sin Git):** ejecutar **`scripts\actualizar_superseba.bat`** (baja `main` vía PowerShell sin token, conserva `config_rutas.txt`/logs/`planes/`, compila `ayudante_paneles.gpan` → `.cgp` con `pc.exe` y genera `SuperSeba_dist.zip`; también acepta arrastrar un `.zip`). Para empaquetado offline usar **`scripts\publicar.bat`**.
- **Tags en GitHub:** `v1.0-estable` (base single-plan), `v1.2` (`SuperSeba`, `ayudante.data/`, `publicar.bat`, multi-plan, `actualizar_cavidades.lava` y avances on-demand).

---

## 3. Hallazgos Técnicos y Convenciones Verificadas
- **Documentación oficial en GitHub:** `documentacion/File_html/File/` (`Lava/`, `Macro/`, `Python/`) y `documentacion/View_html/View/CreateSection.htm`.
- **Archivos estándar Vulcan recomendados para compartir entre proyectos:** `<proj>.scd` (paleta/leyendas), templates de atributos (`LP`), `*.sdf.spec` (vistas/cortes), `<proj>.pcd` (símbolos/primitivas) y specs de importación (`*.spec`/`*.icf`).
- **GPAN en Vulcan 11 (versión oficial laboral) / 12:**
  - Usar siempre **paneles planos** (evitar `notebook`/`tab`, cuyos controles retornan vacío en `get_string`).
  - Botones apilados en bloque requieren `inplace_buttons = true;`.
  - Campos dinámicos de solo lectura usan `editbox` con `readonly = true;`; párrafos informativos estáticos usan `statictext` con `wrap = true;`.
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
1. **Validar `v1.2` en Vulcan desde `SuperSeba_dist.zip`:** probar `Configurador` (PC limpio), `Importar Plan` (sin `1/0/0` + layer `LIMITES_<PLAN>`), `Actualizar Cavidades` (sin `rutas.txt` + inventario incremental), `Visualizar Bloque` (cortes, Geología `±50 m`, avances on-demand a `%TEMP%`, reporte `mmm-yy` con KPIs) y paneles futuros `statictext`.
2. **Multi-Plan en `Visualizar Bloque` y `Comparar Planes`:** permitir elegir qué plan importado (`BUDGET` / `FORECAST` / `TRIMESTRAL`) visualizar desde `ayudante.data/planes/<SLOT>/` e implementar el comparador mensual tabular + 3D.
3. **`Cepedeitor (Auditar Bloques)`:** recorredor interactivo de objetos `(SIN_BLOQUE)` (incl. `Mina_Este`) + herramientas de diseño (`megajoint`, largos/pendientes, `limpiador.py`).
4. **`Onimus Prime (Asociacion Geologica)` y `NailBox (Revision Geomecanica)`:** curaduría por bloque guardada en CSV compartido + integración con `Visualizar Bloque` (incluyendo Puntos CSV `TARUGOS`/`Q_BARTON` filtrados por XYZ).
5. **`Alvarito (Generar Plan)`:** emisión de sólidos `.00t` y líneas `.arch_d` limpios para Corto Plazo con atributos estandarizados (`NIVEL`/`TECHO`, `MES_BUDGET`/`MES_FC`/`MES_TRIMESTRAL`, `COMENTARIO_MP`), pintado según leyenda `alh.scd` y LOG en red.
6. **Importaciones adicionales:** `.arch_d` de *Proyectos*, *Troyas* y *Rutas*, y sincronización opcional de estándares Vulcan (`.scd`, `.pcd`, `.sdf.spec`).
