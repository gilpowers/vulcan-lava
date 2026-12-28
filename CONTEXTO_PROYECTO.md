# Contexto y Estado del Proyecto `vulcan-lava` — **`SuperSeba 2027`** (`v2.0-estable`)

Documento maestro para retomar el desarrollo en **Antigravity Web** o en cualquier sesión nueva partiendo directamente desde GitHub (`https://github.com/gilpowers/vulcan-lava`).

---

## 1. Filosofía Operativa y Bloques de `SuperSeba 2027`
`SuperSeba 2027` (`scripts/ayudante.lava` `v5.0`) muestra arriba la **Efeméride del día** combinando **2 calendarios** (`ayudante.data/calendario_eventos.csv` general + `ayudante.data/calendario_personal.csv` personal), opera con **3 bloques ordenados** (`Configurar → Visualizar → Crear`), botones sin números y una regla estricta sobre la red:

1. **Bloque `Configurar`:**
   - **`Configurador de Rutas (PLAN n)`** (`configurador_rutas.lava` `v4.0`):
     - **`Bienvenida`** (`cfg_bienvenida`): crea automáticamente el árbol local (`geo\01_BD_CANALETAS`, `geo\02_BD_SONDAJES`, `geo\08_ESTRUCTURAS_MAYORES`, `cavidades\`, `planes\`), **solicita el cumpleaños del usuario** y lo registra como primer evento en `calendario_personal.csv` (conservado al actualizar), y auto-detecta Geología en red.
     - **`Gestionar Planes PLAN (n)`** (`cfg_planes_menu` → `cfg_plan_edit`): agrega, edita y elimina **`1..N` planes** con checkboxes de clasificación (`BUDGET` / `FC` / `TRIM`, exactamente uno) y **nombre estricto**: `BUDGET_<YYYY>`, `FC_<YYYY>_<MM>`, `TRIM_<YYYY>_<MM>` (`MM` de `00` a `12`). Migra automáticamente claves legacy (`BUDGET_*`/`FC_*`/`TRIM_*`) y sincroniza claves para `subidor.lava` / `actualizar_planes.lava`.
   - **`Importar Plan (Generar Inventario)`** (`generar_inventario.lava` `v4.0`): flujo en **2 paneles GPAN** (`imp_plan_menu` dinámico `PLAN (n)` + botón directo a configurar/agregar planes → `imp_plan_opts`): *Importar ejes `.arch_d`* (cabecera `FMT_4`, renombrado `<PLAN>_<MODELO>` + asignación manual), *Importar sólidos* (`.7z/.zip/carpeta` Red→Local con caché `.solidos_sync.meta`), *Importar CWH* (`.csv/.xlsx` hoja `BD` y fechas normalizadas), opción **`Crear inventario y layer resumen del plan`** (`RESUMEN_<PLAN>`) e índice maestro `ayudante.data/planes/planes_index.csv`.
2. **Bloque `Visualizar` (Solo local — NUNCA modifica la red):**
   - **`Actualizar desde la Red`** (`act_red_menu`): Topografías DWG (`topos_2027_r5.lava`), **Plan en Curso - Trimestral** (`actualizar_planes.lava` `v1.4`), **Cavidades `.00t`** (`actualizar_cavidades.lava` `v1.4`: lee `CAVIDADES_DIR`/`CAVIDADES_LOCAL` desde `config_rutas.txt`, solo modelos válidos sin subcarpetas, backup desmarcado, `octurbe => 10`, umbral `0.65` y limpieza de duplicados/obsoletos locales), y 2 botones directos para **Puntos CSV: Tarugos** y **Q_Barton** (`importar_csv_generico.lava`).
   - **`Geologia (Canaletas y Sondajes)`** (`geologia_generico.lava` `v1.5`, validado OK).
   - **`Visualizar Bloque (Inventario)`** (`visualizar_por_bloque.lava` `v4.0`): selector dinámico **`PLAN (n)`** (`vis_plan` leyendo `ayudante.data/planes/*`, incluye legacy) → `vis_modelo` → `vis_bloque`, limpieza y respaldo de ejes sin escaneo `"*"`, auto-importación de `.dwg` faltantes si `TOPOS_RED` está configurado, log de tiempos en `visualizar_bloque.log`, informe mensual en consola (`mmm-yy`, `Oz Au Tot`, Ley g/t, Oz/m), cortes `VIEW_SEC_CREATE`, Geología `±50 m` y avances on-demand.
   - *Futuro:* **`Conciliar Planes (Multi-Plan: 1..N)`** (`fut_comparar`).
3. **Bloque `Crear` (Escribe en la red / BD compartida — SIEMPRE con LOG):**
   - **`Modificar un Diseno`** (`subidor.lava` `v2.5`, validado OK): archiva `.arch_d` vía `FILES_DESIGN_ARCHIVE` (`ignore`), diff `POLHED`, respaldo en `backup/` y registro en `log_cambios.csv`.
   - *Futuro:* **`Cepedeitor (Auditar Bloques)`** (`fut_cepedeitor`), **`Onimus Prime (Asociacion Geologica)`** (`fut_onimus`), **`NailBox (Revision Geomecanica)`** (`fut_nailbox`), **`Alvarito (Generar Plan)`** (`fut_alvarito`).

---

## 2. Distribución, Compilación y Versión Oficial de Vulcan
- **Versión oficial en entorno laboral:** **Maptek Vulcan 11** (compatible también con Vulcan 12).
- **En PC laboral con Maptek Vulcan 11 (sin Git):** ejecutar **`scripts\actualizar_superseba.bat`** (baja `main` vía PowerShell sin token, conserva `config_rutas.txt`/`calendario_personal.csv`/logs/`planes/`, copia `calendario_eventos.csv`, compila `ayudante_paneles.gpan` (`v2.0`) → `.cgp` con `pc.exe` dentro de `ayudante.data\` y se auto-actualiza si el `.bat` cambió).
- **Nota sobre `ayudante_paneles.cgp`:** el binario `.cgp` debe recompilarse en Windows con `pc.exe` de Maptek Vulcan 11 (vía `scripts\actualizar_superseba.bat`).
- **Tags en GitHub:** `v1.0-estable`, `v1.2`, `v1.3`, `v1.3.1`, `v1.3.2`, `v1.3.3`, `v1.3.4`, `v1.3.5`, `v2.0-estable`.

---

## 3. Hallazgos Técnicos y Convenciones Verificadas
- **Documentación oficial en GitHub:** `documentacion/File_html/File/` (`Lava/`, `Macro/`, `Python/`) y `documentacion/View_html/View/CreateSection.htm`.
- **Archivos estándar Vulcan recomendados para compartir entre proyectos:** `<proj>.scd` (paleta/leyendas), templates de atributos (`LP`), `*.sdf.spec` (vistas/cortes), `<proj>.pcd` (símbolos/primitivas) y specs de importación (`*.spec`/`*.icf`).
- **Reglas críticas Maptek Vulcan 11:**
  - **NUNCA usar `Lava::Show()` con `%`** (Vulcan 11 lo interpreta como `printf` de C y cierra Envisage en seco).
  - **NUNCA usar `new Triangulation` ni `Triangulation->new` con `use Macro;`** (`Macro` exporta `Macro::Triangulation($)`): usar siempre **`"Triangulation"->new($ruta)`** y `Class->new(...)` directo.
- **GPAN en Vulcan 11 (versión oficial laboral) / 12:**
  - Usar siempre **paneles planos** (evitar `notebook`/`tab`, cuyos controles retornan vacío en `get_string`).
  - `combobox` usa `read_only = true;`; `editbox` usa `readonly = true;` (y `uppercase = true;` cuando aplica).
  - Botones apilados en bloque requieren `inplace_buttons = true;`.
  - No existe `Lava::YesNo`: usar `Lava::Panel->new()` (`execute` retorna booleano OK/Cancel).
- **Reglas `PLAN (n)` (`config_rutas.txt` + `ayudante.data/planes/`):**
  - `PLANES_LISTA=<PLAN1>,<PLAN2>,...` + claves `PLAN_<PLAN>_{TIPO,BASE_RED,EJES_RED,EJES_LOCAL,SOLIDOS_RED,SOLIDOS_LOCAL,CWH_CSV}`.
  - Fórmulas estrictas: `BUDGET_\d{4}`, `FC_\d{4}_(0[0-9]|1[0-2])`, `TRIM_\d{4}_(0[0-9]|1[0-2])`.
  - Índice maestro de planes importados: `ayudante.data/planes/planes_index.csv` + `planes/<PLAN>/plan_meta.txt`.
- **Dibujo de polígonos y texto en Lava (`Lava::Obj`):**
  - Coordenadas: `$coords->i(0, $x0, $y0, $z, 0, 0)` (`Move to`), vértices `1..N` con `$t = 1` (`Draw to`) y repetir vértice `0` al final para cierre visual.
  - Estilo y espesor de línea: `($espesor - 1) * 10 + $estilo` (`estilo 0` sólida, `estilo 1` punteada), `$poly->pattern(0)`.
  - Texto Arial sólido horizontal: `control("TXT_NEW")`, `font(44)`, `size(3)`, `scale(10)`, `angle(0.0)` (radianes).
  - Paleta estándar Vulcan (`alh.scd`, grilla `16×16` base `1`): `1`=Verde, `2`=Cyan, `3`=Azul, `4`=Magenta, `5`=Rojo, `6`=Naranjo, `7`=Amarillo, `17`=Vainilla/Ocre apagado, `23`=Celeste, `29`=Gris oscuro, `32`=Blanco, `219`=Negro.
- **Estándar de atributos limpios en `.00t` para Corto Plazo (`Alvarito`, validado sobre `3.817` sólidos):**
  - *Identificación:* `MODELO`, `BLOQUE` *(nota: `Mina_Este` viene sin `BLOQUE` en los `.00t`)*, `VETA`, `METODO` (`BE`/`DR`), `TIPO` (`SLS`/`LE`), `CALIDAD` (`MINERAL`/`MARGINAL`), `RECATEGORY` (`1/2/3`).
  - *Geometría:* `NIVEL` (piso `Z_min`), `TECHO` (`Z_max`), `SAVGWID`, `SHEIGHT`.
  - *Reservas / Leyes:* `TON_RES`, `AU_RES`, `AG_RES`, `ZN_RES`, `NSR`, `OZ_AU`.
  - *Alertas:* `RIESGO_GEO1`, `RIESGO_GEO2`, `CONDICION`.
  - *Conciliación y comunicación:* `MES_BUDGET`, `MES_FC`, `MES_TRIMESTRAL`, `COMENTARIO_MP`.
- **Reglas de codificación:** todos los módulos en `scripts/ayudante.data/*.lava` terminan en `1;`; `ayudante.lava` limpia `$! = 0; $@ = "";` antes de `do $ruta`; mantener `SetActiveWindow("PRIMARY")` en `actualizar_planes.lava`.

---

## 4. Lista de Pendientes (Hoja de Ruta)
1. **Compilar y validar `v2.0-estable` en Maptek Vulcan 11:** ejecutar `scripts\actualizar_superseba.bat` en Windows para recompilar `ayudante_paneles.gpan` (`v2.0`) → `.cgp` y validar:
   - Actualizador (descarga `main`, sin `SuperSeba_dist.zip`, `pushd` en `pc.exe`, auto-actualización del `.bat`).
   - Menú `SuperSeba 2027 - v2.0-estable`, Efeméride dual (`calendario_eventos.csv` + `calendario_personal.csv`) y botón `Conciliar Planes`.
   - `Bienvenida`: árbol local + cumpleaños en `calendario_personal.csv`.
   - `PLAN (n)`: agregar/editar/eliminar planes con validación de fórmulas (`BUDGET_2027`, `FC_2027_03`, `FC_2026_12`, `TRIM_2027_01`), migración legacy, `Importar Plan` y selector dinámico en `Visualizar Bloque`.
   - `Visualizar Bloque` (`visualizar_bloque.log`, auto-importación `.dwg`, limpieza sin `"*"`) y `Actualizar Cavidades` (`octurbe`, umbral `0.65`, limpieza obsoletos).
2. **Próximo lote `PLAN (n)` — Rediseño `cfg_plan_edit`, eliminación completa y compatibilidad global:**
   - **Rediseño integral del panel `cfg_plan_edit`** (`ayudante_paneles.gpan` + `configurador_rutas.lava`) en **4 bloques ordenados**:
     1. **1) Ruta del Plan:** carpeta base en red (`01.Plan_Entregables`) + botón auto-detectar.
     2. **2) Nombre del Plan según especificaciones:**
        - **Radio box** (`radiobutton` bank): `BUDGET` / `FC` / `TRIM`.
        - **Panel/selector con año**: `2026` / `2027`.
        - **Cuadro de texto para meses** (`editbox`, `00` a `12`): deshabilitado si es `BUDGET` (o valor por defecto `00`), armando automáticamente `BUDGET_YYYY`, `FC_YYYY_MM` o `TRIM_YYYY_MM`.
     3. **3) Carpetas del Plan en Red** (pobladas automáticamente desde la ruta del plan): **Sólidos** (`.7z`/`.zip`/carpeta), **Ejes** (`.arch_d`) y **CWH** (`.xlsx`/`.csv`).
     4. **4) Carpetas del Plan Local** (nombre automático a partir del nombre del plan, bajo `<BASE_LOCAL>\planes\<NOMBRE_PLAN>\`): carpeta **`solidos.tri`**, carpeta **`ejes.tri`** (para contener los `.arch_d`) y archivo **`cwh.csv`**.
   - En `Gestionar Planes PLAN (n)` (`configurador_rutas.lava`), **Eliminar Plan** debe limpiar de forma integral (**solo local / DGD, nunca la red**):
     - Registro en `config_rutas.txt` (`PLANES_LISTA` y `PLAN_<PLAN>_*`), incluyendo limpieza/reasignación de claves legacy (`TRIM_*`, `SUBIDOR_ORIGEN_DIR`, `EJES_ARCHD_DIR`, `SOLIDOS_*`, `CWH_TOTAL_CSV`) si apuntaban al plan eliminado.
     - **Sólidos locales** del plan (`PLAN_<PLAN>_SOLIDOS_LOCAL`, con validación estricta de que sea ruta local y no de red).
     - **Layers importadas y creadas en el DGD** asociadas al plan (`<PLAN>_*`, layers registradas en `planes/<PLAN>/inventario_objetos.csv` y `RESUMEN_<PLAN>`).
     - **Inventario y metadatos locales**: carpeta `ayudante.data/planes/<PLAN>/`, actualización de `planes_index.csv` y limpieza de `plan_activo.txt` + espejos raíz (`inventario_*.csv`, `reportes_bloques/`) si correspondían al plan borrado.
   - **Compatibilidad global al eliminar planes:** actualizar **`Visualizar Bloque`**, **`Importar Plan`**, **`Actualizar Planes`**, **`Subidor`** y cualquier otro módulo que referencie planes (incl. futuro `Conciliar Planes`) para recargar la lista vigente y asegurar que un plan eliminado desaparezca inmediatamente de todas las opciones y no reaparezca por migración legacy.
3. **`Conciliar Planes` (`fut_comparar`):** comparador mensual tabular (deltas de metros, ton, Oz Au, Ley g/t, bloques nuevos/postergados/adelantados) + superposición 3D en Vulcan entre cualesquiera de los `N` planes importados.
4. **`Cepedeitor (Auditar Bloques)`:** recorredor interactivo de objetos `(SIN_BLOQUE)` (incl. `Mina_Este`) con sugerencia inteligente por cercanía XYZ, geometría, nombre de vetas y agrupación instintiva + herramientas de diseño (`megajoint`, largos/pendientes, `limpiador.py`).
5. **`Onimus Prime (Asociación Geológica)`:** curaduría geológica por bloque en CSV compartido asociando sondajes, canaletas, vetas, fallas, diques y filones (`08_ESTRUCTURAS_MAYORES`) e integración con `Visualizar Bloque`.
6. **`NailBox (Revisión Geomecánica)`:** revisión por bloque en CSV compartido que asocia cavidades, registra condiciones geomecánicas (`Q_Barton`, `Tarugos`), asigna fortificación y evalúa riesgos (`RIESGO_GEO1/2`), desplegado automáticamente en `Visualizar Bloque`.
7. **`Alvarito (Generar Plan)`:** emisión de sólidos `.00t` y líneas `.arch_d` limpios para Corto Plazo con atributos estandarizados (`NIVEL`/`TECHO`, `MES_BUDGET`/`MES_FC`/`MES_TRIMESTRAL`, `COMENTARIO_MP`), pintado según leyenda `alh.scd` y LOG en red.
8. **Importaciones adicionales:** `.arch_d` de *Proyectos*, *Troyas* y *Rutas*, y sincronización opcional de estándares Vulcan (`.scd`, `.pcd`, `.sdf.spec`).
