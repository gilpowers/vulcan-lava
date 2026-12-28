# Contexto y Estado del Proyecto `vulcan-lava` — **`SuperSeba 2027`** (`v1.3.5`)

Documento maestro para retomar el desarrollo en **Antigravity Web** o en cualquier sesión nueva partiendo directamente desde GitHub (`https://github.com/gilpowers/vulcan-lava`).

---

## 1. Filosofía Operativa y Bloques de `SuperSeba 2027`
`SuperSeba 2027` (`scripts/ayudante.lava` `v4.2`) muestra arriba la **Efeméride del día** (`ayudante.data/calendario_eventos.csv`, incluido en distribución), opera con **3 bloques ordenados** (`Configurar → Visualizar → Crear`), botones sin números y una regla estricta sobre la red:

1. **Bloque `Configurar`:**
   - **`Configurador de Rutas (Multi-Plan)`** (`configurador_rutas.lava` `v3.3`): botón **`Bienvenida`** (`cfg_bienvenida`) que crea automáticamente el árbol local completo desde una carpeta base (`geo\01_BD_CANALETAS`, `geo\02_BD_SONDAJES`, `geo\08_ESTRUCTURAS_MAYORES`, `cavidades\`, `planes\<LP_BUDGET_2027|LP_FC_2027_03+9|MP_TRIM_2027_01-enero>\`) y auto-detecta rutas en red desde `01.Plan_Entregables`. Soporte `.7z`/`.zip` en sólidos red y `.xlsx`/`.csv` en CWH.
   - **`Importar Plan (Generar Inventario)`** (`generar_inventario.lava` `v3.3`): flujo en **2 paneles GPAN** (`imp_plan_menu` → `imp_plan_opts`): *Importar ejes `.arch_d`* (renombrado estándar `<PLAN>_<MODELO>` + asignación manual si no se detecta), *Importar sólidos* (`.7z/.zip/carpeta` Red→Local con caché `.solidos_sync.meta`), *Importar CWH* (`.csv/.xlsx` hoja `BD`, cabecera `FMT_4` y fechas normalizadas), y opción unificada **`Crear inventario y layer resumen del plan`** (`RESUMEN_<PLAN>`, réplica 1:1 de `limites_minas` + `limites_bloques` con textos por bloque). Sin `Lava::Show()` ni barras de progreso.
2. **Bloque `Visualizar` (Solo local — NUNCA modifica la red):**
   - **`Actualizar desde la Red`** (`act_red_menu`): Topografías DWG (`topos_2027_r5.lava`), **Plan en Curso - Trimestral** (`actualizar_planes.lava` `v1.4`), **Cavidades `.00t`** (`actualizar_cavidades.lava` `v1.4`: solo carpetas de modelos válidos sin subcarpetas, backup desmarcado por defecto, `octurbe => 10`, umbral `0.65` y limpieza de duplicados/obsoletos locales), y 2 botones directos para **Puntos CSV: Tarugos** y **Q_Barton** (`importar_csv_generico.lava`).
   - **`Geologia (Canaletas y Sondajes)`** (`geologia_generico.lava` `v1.5`, validado OK).
   - **`Visualizar Bloque (Inventario)`** (`visualizar_por_bloque.lava` `v3.1`): flujo **Multi-Plan en 3 pasos** (`vis_plan` → `vis_modelo` → `vis_bloque`), checkbox **`Limpiar pantalla antes de cargar`** (`FILES_DESIGN_DESEL` sin escaneo global `"*"` + `FILES_UNDER_REMALL`), respaldo de ejes sin `"*"`, auto-importación de `.dwg` faltantes si `TOPOS_RED` está configurado, medición de tiempos por etapa en `visualizar_bloque.log`, informe mensual en consola (`mmm-yy`, `Oz Au Tot`, Ley g/t, Oz/m), cortes `VIEW_SEC_CREATE`, Geología `±50 m` y avances on-demand.
   - *Futuro:* **`Comparar Planes (Budget / Forecast / Trimestral)`** (`fut_comparar`).
3. **Bloque `Crear` (Escribe en la red / BD compartida — SIEMPRE con LOG):**
   - **`Modificar un Diseno`** (`subidor.lava` `v2.5`, validado OK): archiva `.arch_d` vía `FILES_DESIGN_ARCHIVE` (`ignore`), diff `POLHED`, respaldo en `backup/` y registro en `log_cambios.csv`.
   - *Futuro:* **`Cepedeitor (Auditar Bloques)`** (`fut_cepedeitor`), **`Onimus Prime (Asociacion Geologica)`** (`fut_onimus`), **`NailBox (Revision Geomecanica)`** (`fut_nailbox`), **`Alvarito (Generar Plan)`** (`fut_alvarito`).

---

## 2. Distribución, Compilación y Versión Oficial de Vulcan
- **Versión oficial en entorno laboral:** **Maptek Vulcan 11** (compatible también con Vulcan 12).
- **En PC laboral con Maptek Vulcan 11 (sin Git):** ejecutar **`scripts\actualizar_superseba.bat`** (baja `main` vía PowerShell sin token, conserva `config_rutas.txt`/`calendario_personal.csv`/logs/`planes/`, copia `calendario_eventos.csv`, compila `ayudante_paneles.gpan` (`v1.23`) → `.cgp` con `pc.exe` de Vulcan 11 y se auto-actualiza si el `.bat` cambió).
- **Tags en GitHub:** `v1.0-estable`, `v1.2`, `v1.3`, `v1.3.1`, `v1.3.2`, `v1.3.3`, `v1.3.4`, `v1.3.5`.

---

## 3. Hallazgos Técnicos y Convenciones Verificadas
- **Documentación oficial en GitHub:** `documentacion/File_html/File/` (`Lava/`, `Macro/`, `Python/`) y `documentacion/View_html/View/CreateSection.htm`.
- **Archivos estándar Vulcan recomendados para compartir entre proyectos:** `<proj>.scd` (paleta/leyendas), templates de atributos (`LP`), `*.sdf.spec` (vistas/cortes), `<proj>.pcd` (símbolos/primitivas) y specs de importación (`*.spec`/`*.icf`).
- **Reglas críticas Maptek Vulcan 11:**
  - **NUNCA usar `Lava::Show()` con `%`** (Vulcan 11 lo interpreta como `printf` de C y cierra Envisage en seco).
  - **NUNCA usar `new Triangulation` ni `Triangulation->new` con `use Macro;`** (`Macro` exporta `Macro::Triangulation($)`): usar siempre **`"Triangulation"->new($ruta)`** y `Class->new(...)` directo.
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
1. **Compilar y validar `v1.3.5` en Maptek Vulcan 11:** ejecutar `scripts\actualizar_superseba.bat` en Windows para recompilar `ayudante_paneles.gpan` (`v1.23`) → `.cgp` y validar `Importar Plan`, `Visualizar Bloque` (`visualizar_bloque.log`, auto-importación de topos `.dwg` y limpieza sin `"*"`), `Actualizar Cavidades` (`octurbe`, umbral `0.65`, limpieza de duplicados/obsoletos) y `Efeméride del día`.
2. **Próximo lote `ayudante` (Calendario dual y cumpleaños):**
   - Soportar **2 calendarios de eventos** en `ayudante.lava`: el calendario general (`ayudante.data/calendario_eventos.csv`, actualizado desde el repo) y un **calendario personal** (`ayudante.data/calendario_personal.csv`, conservado por `actualizar_superseba.bat`).
   - En la **primera configuración** (`configurador_rutas.lava` / `Bienvenida`), pedir el **cumpleaños del usuario** e ingresarlo automáticamente como primer evento en `calendario_personal.csv`.
3. **Próximo lote `PLAN (n)` — Nueva filosofía dinámica de Importar Planes (`1..N` planes):**
   - Reemplazar los 3 slots fijos (`BUDGET`, `FC`, `TRIM`) por un gestor dinámico **`PLAN (n)`**: selección de carpeta de plan (auto-detección desde `01.Plan_Entregables` o rutas manuales), clasificación (`Budget`, `Forecast`, `Trimestral`) y **nombre manual restringido a las fórmulas**:
     - `BUDGET_<YYYY>` (ej. `BUDGET_2027`)
     - `FC_<YYYY>_<MM>` (ej. `FC_2027_03`, `FC_2026_12`, con `MM` de `00` a `12`)
     - `TRIM_<YYYY>_<MM>` (ej. `TRIM_2027_01`, con `MM` de `00` a `12`)
   - Persistir el registro de planes importados (`planes/<PLAN>/plan_meta.txt` + índice maestro) con opción de actualizar o eliminar copias locales, y poblar dinámicamente el selector de planes en **`Visualizar Bloque`**, **`Conciliar Planes`** y demás módulos que referencien planes.
4. **`Conciliar Planes` (`fut_comparar`):** comparador mensual tabular (deltas de metros, ton, Oz Au, Ley g/t, bloques nuevos/postergados/adelantados) + superposición 3D en Vulcan entre cualesquiera de los `N` planes importados.
5. **`Cepedeitor (Auditar Bloques)`:** recorredor interactivo de objetos `(SIN_BLOQUE)` (incl. `Mina_Este`) con **sugerencia inteligente de bloques** por cercanía XYZ, geometría, nombre de vetas y agrupación instintiva según lo archivado + herramientas de diseño (`megajoint`, largos/pendientes, `limpiador.py`).
6. **`Onimus Prime (Asociación Geológica)`:** curaduría geológica por bloque en CSV compartido asociando **sondajes, canaletas, vetas, fallas, diques y filones** (incluyendo `08_ESTRUCTURAS_MAYORES`) e integración con `Visualizar Bloque`.
7. **`NailBox (Revisión Geomecánica)`:** revisión por bloque en CSV compartido que **asocia cavidades**, registra condiciones geomecánicas (`Q_Barton`, `Tarugos`), asigna **fortificación** y evalúa **riesgos geomecánicos del proyecto (factibilidad)** (`RIESGO_GEO1/2`), desplegado automáticamente en `Visualizar Bloque`.
8. **`Alvarito (Generar Plan)`:** emisión de sólidos `.00t` y líneas `.arch_d` limpios para Corto Plazo con atributos estandarizados (`NIVEL`/`TECHO`, `MES_BUDGET`/`MES_FC`/`MES_TRIMESTRAL`, `COMENTARIO_MP`), pintado según leyenda `alh.scd` y LOG en red.
9. **Importaciones adicionales:** `.arch_d` de *Proyectos*, *Troyas* y *Rutas*, y sincronización opcional de estándares Vulcan (`.scd`, `.pcd`, `.sdf.spec`).
