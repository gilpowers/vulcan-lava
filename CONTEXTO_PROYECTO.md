# Contexto y Estado del Proyecto `vulcan-lava` — **`SuperSeba 2027`** (`v2.0r1-estable`)

Documento maestro para retomar el desarrollo en **Antigravity Web** o en cualquier sesión nueva partiendo directamente desde GitHub (`https://github.com/gilpowers/vulcan-lava`).

---

## 1. Filosofía Operativa y Bloques de `SuperSeba 2027`
`SuperSeba 2027` (`scripts/ayudante.lava` `v5.1`) muestra arriba la **Efeméride del día** combinando **2 calendarios** (`ayudante.data/calendario_eventos.csv` general + `ayudante.data/calendario_personal.csv` personal), opera con **3 bloques ordenados** (`Configurar → Visualizar → Crear`), botones sin números y una regla estricta sobre la red:

1. **Bloque `Configurar`:**
   - **`Configurador de Rutas (PLAN n)`** (`configurador_rutas.lava` `v4.1`):
     - **`Bienvenida`** (`cfg_bienvenida`): crea automáticamente el árbol local (`geo\01_BD_CANALETAS`, `geo\02_BD_SONDAJES`, `geo\08_ESTRUCTURAS_MAYORES`, `cavidades\`, `planes\`), **solicita el cumpleaños del usuario** (`calendario_personal.csv`) y auto-detecta Geología en red.
     - **`Gestionar Planes PLAN (n)`** (`cfg_planes_menu` → `cfg_plan_edit` en **4 bloques**):
       1. **Ruta del Plan** (base red `01.Plan_Entregables` + auto-detección).
       2. **Nombre guiado en 3 partes:** `radiobutton` tipo (`BUDGET`/`FC`/`TRIM`) + `radiobutton` año (`2026`/`2027`) + `editbox` mes (`00`..`12`, deshabilitado en `BUDGET` con `enable = "$(rad_tipo_budget)!1"`).
       3. **Carpetas en Red** (pobladas automáticamente): Sólidos, Ejes y CWH.
       4. **Carpetas Locales** (automáticas desde nombre del plan bajo `<BASE_LOCAL>\planes\<PLAN>\`): `solidos.tri`, `ejes.tri` (para `.arch_d`) y `cwh.csv`.
     - **Eliminación integral** (nunca toca la red): borra `solidos.tri`/`ejes.tri`/`cwh.csv` con guarda estricta de ruta local, quita layers `<PLAN>_*` y `RESUMEN_<PLAN>` del DGD, elimina `planes/<PLAN>/`, actualiza `planes_index.csv`, limpia `plan_activo.txt`/espejos raíz si correspondían y re-sincroniza claves legacy fijando **`PLANES_MIGRADOS=1`**.
   - **`Importar Plan (Generar Inventario)`** (`generar_inventario.lava` `v4.1`): flujo en **2 paneles GPAN** (`imp_plan_menu` dinámico `PLAN (n)` → `imp_plan_opts`), copia `.arch_d` estandarizados (`FMT_4`) a `ejes.tri`, sólidos Red→`solidos.tri`, CWH→`CWH_BD.csv` + `cwh.csv`, capa `RESUMEN_<PLAN>` e índice `planes/planes_index.csv`. Respeta `PLANES_MIGRADOS=1`.
2. **Bloque `Visualizar` (Solo local — NUNCA modifica la red):**
   - **`Actualizar desde la Red`** (`act_red_menu`): Topografías DWG (`topos_2027_r5.lava`), **Plan en Curso - Trimestral** (`actualizar_planes.lava` `v1.5`, compatible con `PLAN (n)` / `PLANES_MIGRADOS=1`), **Cavidades `.00t`** (`actualizar_cavidades.lava` `v1.4`), y 2 botones directos para **Tarugos** y **Q_Barton** (`importar_csv_generico.lava`).
   - **`Geologia (Canaletas y Sondajes)`** (`geologia_generico.lava` `v1.5`, validado OK).
   - **`Visualizar Bloque (Inventario)`** (`visualizar_por_bloque.lava` `v4.1`): selector dinámico **`PLAN (n)`** recargado en cada ciclo (`vis_plan`), limpieza y respaldo de ejes sin `"*"`, auto-importación de `.dwg` faltantes, log de tiempos en `visualizar_bloque.log`, cortes `VIEW_SEC_CREATE`, Geología `±50 m` y avances on-demand.
   - *Futuro:* **`Conciliar Planes (Multi-Plan: 1..N)`** (`fut_comparar`).
3. **Bloque `Crear` (Escribe en la red / BD compartida — SIEMPRE con LOG):**
   - **`Modificar un Diseno`** (`subidor.lava` `v2.6`, compatibilidad `PLAN (n)` / `PLANES_MIGRADOS=1`): archiva `.arch_d` vía `FILES_DESIGN_ARCHIVE` (`ignore`), diff `POLHED`, respaldo en `backup/` y registro en `log_cambios.csv`.
   - *Futuro:* **`Cepedeitor (Auditar Bloques)`** (`fut_cepedeitor`), **`Onimus Prime (Asociacion Geologica)`** (`fut_onimus`), **`NailBox (Revision Geomecanica)`** (`fut_nailbox`), **`Alvarito (Generar Plan)`** (`fut_alvarito`).

---

## 2. Distribución, Compilación y Versión Oficial de Vulcan
- **Versión oficial en entorno laboral:** **Maptek Vulcan 11** (compatible también con Vulcan 12).
- **En PC laboral con Maptek Vulcan 11 (sin Git):** ejecutar **`scripts\actualizar_superseba.bat`** (o `scripts\actualizar_superseba.bat v2.0r1-estable`), que baja desde GitHub vía PowerShell sin token, conserva `config_rutas.txt`/`calendario_personal.csv`/logs/`planes/`, copia `calendario_eventos.csv`, compila `ayudante_paneles.gpan` (`v2.1`) → `.cgp` dentro de `ayudante.data\` y se auto-actualiza si cambió.
- **Tags en GitHub:** `v1.0-estable`, `v1.2`, `v1.3`, `v1.3.1`, `v1.3.2`, `v1.3.3`, `v1.3.4`, `v1.3.5`, `v2.0-estable`, `v2.0r1-estable`.

---

## 3. Hallazgos Técnicos y Convenciones Verificadas
- **Documentación oficial en GitHub:** `documentacion/File_html/File/` (`Lava/`, `Macro/`, `Python/`) y `documentacion/View_html/View/CreateSection.htm`.
- **Reglas críticas Maptek Vulcan 11:** nunca usar `Lava::Show()` con `%`; usar `"Triangulation"->new($ruta)` con `use Macro;`; paneles GPAN planos (`combobox` usa `read_only = true;`, `editbox` usa `readonly = true;`, `enable = "$(rad_tipo_budget)!1"` para deshabilitar mes en `BUDGET`); `Lava::Panel->new()` en lugar de `Lava::YesNo`.
- **Reglas `PLAN (n)` (`config_rutas.txt` + `ayudante.data/planes/`):**
  - `PLANES_MIGRADOS=1` + `PLANES_LISTA=<PLAN1>,<PLAN2>,...` + claves `PLAN_<PLAN>_{TIPO,BASE_RED,EJES_RED,EJES_LOCAL,SOLIDOS_RED,SOLIDOS_LOCAL,CWH_CSV,CWH_LOCAL}`.
  - Fórmulas estrictas: `BUDGET_(2026|2027)`, `FC_(2026|2027)_(0[0-9]|1[0-2])`, `TRIM_(2026|2027)_(0[0-9]|1[0-2])`.
  - Rutas locales automáticas: `<BASE_LOCAL>\planes\<PLAN>\solidos.tri`, `ejes.tri`, `cwh.csv`.
  - Índice maestro: `ayudante.data/planes/planes_index.csv` + `planes/<PLAN>/plan_meta.txt`.
- **Estándar de atributos limpios en `.00t` para Corto Plazo (`Alvarito`):** `MODELO`, `BLOQUE`, `VETA`, `METODO`, `TIPO`, `CALIDAD`, `RECATEGORY`, `NIVEL`, `TECHO`, `SAVGWID`, `SHEIGHT`, `TON_RES`, `AU_RES`, `AG_RES`, `ZN_RES`, `NSR`, `OZ_AU`, `RIESGO_GEO1`, `RIESGO_GEO2`, `CONDICION`, `MES_BUDGET`, `MES_FC`, `MES_TRIMESTRAL`, `COMENTARIO_MP`.
- **Reglas de codificación:** todos los módulos en `scripts/ayudante.data/*.lava` terminan en `1;`; `ayudante.lava` limpia `$! = 0; $@ = "";` antes de `do $ruta`; mantener `SetActiveWindow("PRIMARY")` en `actualizar_planes.lava`.

---

## 4. Lista de Pendientes (Hoja de Ruta)
1. **Validación `v2.0r1-estable` en Maptek Vulcan 11 (completada):** testeo realizado en terreno; los hallazgos y mejoras detectadas quedaron consolidados en el lote siguiente (punto 2).
2. **Próximo lote (`v2.1` — en preparación para implementar y compilar):**
   - **Corrección planes eliminados/fantasmas en `Visualizar Bloque` (`plan configurado → plan importado`):**
     - *Causa actual (`v2.0r1`):* `listar_planes_importados()` en `visualizar_por_bloque.lava` recorre todas las subcarpetas de `ayudante.data/planes/*` (dejando visibles carpetas legacy como `BUDGET/`, `FC/`, `TRIM/`) sin validar contra `PLANES_LISTA` de `config_rutas.txt` ni recargar `config_rutas.txt` dentro de `PLAN_LOOP`.
     - *Corrección:* recargar `config_rutas.txt` en `Visualizar Bloque`, listar **únicamente planes que estén configurados en `PLANES_LISTA` e importados** (`inventario_bloques.csv`), y limpiar carpetas huérfanas en `ayudante.data/planes/` + `planes_index.csv` que ya no existan en `PLANES_LISTA`.
   - **Reorganización del Bloque `Configurar` (flujo unificado):**
     - **`Configurador de Rutas`:** `Bienvenida (Asistente)`, `Carpetas en RED`, `Carpetas Locales` (y vínculos `mklink /J`).
     - **`Gestionar Planes`:**
       - **`Lista de Planes`:** listar planes existentes para **Editar**, **Re-importar**, **Marcar como Plan Actual** (solo `TRIM`, nunca `BUDGET` ni `FC`) o **Eliminar** (limpieza integral local + DGD).
       - **`Agregar e Importar Plan`:** panel unificado similar al actual pero reordenado: **1) Nombre del plan** (3 partes), **2) Carpeta origen con autodetección** (ruta base + Sólidos/Ejes/CWH en red) y **3) Carpetas locales según nombre** (`solidos.tri`, `ejes.tri`, `cwh.csv`) + importación directa.
   - **Reorganización del Bloque `Visualizar` (`ayudante.lava` + `ayudante_paneles.gpan` + `geologia_generico.lava`):**
     - **Mover `Geología` dentro de `Actualizar desde la Red` (`act_red_menu`):** retirar `btn_geol` del menú principal e integrarlo en orden: **Plan** → **Topografías** → **Cavidades** → **Geología** → **CSV** (`Tarugos` / `Q_Barton`).
     - **Rediseño de `Geología` (`geologia_generico.lava` + `geol_menu`):**
       - **3 checkboxes:** `Canaletas`, `Sondajes` y `Estructuras Mayores` (`08_ESTRUCTURAS_MAYORES`).
       - **`Estructuras Mayores` con lógica tipo `nuevo_sol` + fecha por atributos (`mtime`):** archivos con nombre referencial (sin fecha en el nombre), filtro de carpetas válidas (sin `backup`), sincronización incremental comparando timestamp `mtime` (`stat`), preservación de `mtime` en local (`utime`) y limpieza de duplicados obsoletos; soporte `.00t` (y `.arch_d` si aplica).
       - **2 botones:** `Actualizar` (solo descarga/sincronización a local sin cargar en Vulcan) y `Actualizar y Cargar`.
     - **Menú principal del Bloque `Visualizar` simplificado a 3 botones:**
       1. `Actualizar desde la Red (Plan - Topografías - Cavidades - Geología - CSV)` (`btn_act_red`).
       2. `Visualizar Bloque` (`btn_vis`).
       3. `Conciliar Planes (Adherencia)` (`btn_comparar`).
   - **Plan Actual único y aislamiento en `Subidor` (`subidor.lava`) y `Actualizar Planes` (`actualizar_planes.lava`):**
     - Se define **UN único Plan Actual** de trabajo (`PLAN_ACTUAL=<PLAN>`, restringido a planes `TRIM`, nunca `BUDGET` ni `FC`).
     - `Subidor` y `Actualizar Planes` operan exclusivamente sobre `PLAN_ACTUAL`, leyendo `planes/<PLAN_ACTUAL>/inventario_bloques.csv` (no el espejo raíz), exigiendo el prefijo `<PLAN_ACTUAL>_` al detectar la layer en Vulcan (`Subidor`), y sincronizando también `ejes.tri` local (`Actualizar Planes`).
   - **Cotas automáticas en bloques sin `BE` / solo polilíneas (`generar_inventario.lava`):**
     - *Diagnóstico verificado en `TRIM_2026_12`:* los `256/256` bloques con `(S/N)` tienen `Cant_Lineas > 0` y `Cant_Solidos = 0` (ejes sin sólido en ese plan), y bloques solo `DR` (ej. `BK_11`) quedan sin `Base_Z`/`Techo_Z`/`Topos_Sugeridas` por depender de `Es_BE`.
     - *Corrección:* leer XYZ (`$s->coordinates()`) de polilíneas `.arch_d` para completar `bbox`, rellenar `Base_Z`/`Techo_Z`, `Nivel_Inf`/`Nivel_Sup`, `Topos_Sugeridas` y `Nombre_Amistoso` **solo con cotas `(zmin-zmax)`** (sin etiquetas extra de tipo `DR`/`Eje`), habilitando además Geología `±50 m` y cortes para bloques de solo desarrollo.
   - **`Conciliar Planes (Adherencia)` — Versión inicial sobre Sólidos `BE` (`conciliar_planes.lava`):**
     - Fuente de datos: únicamente sólidos **`BE`** (`Es_BE = 1` en `planes/<PLAN>/inventario_solidos.csv`) de `1..N` planes importados.
     - Modos de consulta:
       1. **Comparar Bloque:** desglose en **todos los meses** donde el bloque tiene `Ton_BE > 0` (más mes de inicio/principal) a través de los planes elegidos.
       2. **Comparar Mes:** muestra todos los **bloques** con `Ton_BE > 0` en ese mes a través de los planes comparados.
       3. **Comparar Modelos (Mayores diferencias):** ranking ordenado por **`Δ Ton_BE` + desfase de mes (`Δ Meses`, `Δ Oz_Au`)** por modelo y global.
     - Métricas de Adherencia y salidas:
       - Comparación `Plan Base` vs `Plan(es) Comparado(s)` con estado (**Mismo Mes**, **Adelantado**, **Atrasado**, **Agregado**, **Eliminado**), % de adherencia en bloques y `Ton_BE`, `Δ Ton_BE` y `Δ Oz_Au`.
       - Salida triple: **panel resumen en pantalla** + **exportación CSV completa** + **carga 3D opcional en Vulcan** coloreada por estado/plan.
3. **`Cepedeitor (Auditar Bloques)`:** recorredor interactivo de `(SIN_BLOQUE)` con sugerencia XYZ y herramientas de diseño.
4. **`Onimus Prime (Asociación Geológica)`:** curaduría geológica por bloque en CSV compartido (`08_ESTRUCTURAS_MAYORES`, sondajes, canaletas, vetas, fallas, diques).
5. **`NailBox (Revisión Geomecánica)`:** asociación de cavidades, `Q_Barton`, `Tarugos`, fortificación y riesgos (`RIESGO_GEO1/2`).
6. **`Alvarito (Generar Plan)`:** emisión de sólidos `.00t` y líneas `.arch_d` limpios para Corto Plazo (`alh.scd` + LOG en red).
7. **Importaciones adicionales:** `.arch_d` de *Proyectos*, *Troyas* y *Rutas*, y sincronización opcional de estándares Vulcan (`.scd`, `.pcd`, `.sdf.spec`).
