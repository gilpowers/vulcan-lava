# Contexto y Estado del Proyecto `vulcan-lava` — **`SuperSeba 2027`** (`v2.6-estable`)

Documento maestro para retomar el desarrollo en **Antigravity Web** o en cualquier sesión nueva partiendo directamente desde GitHub (`https://github.com/gilpowers/vulcan-lava`).

---

## 1. Filosofía Operativa y Bloques de `SuperSeba 2027`
`SuperSeba 2027` (`scripts/ayudante.lava` `v5.6`) muestra arriba el resumen de hoy + las **efemérides de hoy y los próximos 7 días (`0..+7`)** en **`statictext` multilínea** (`wrap = true`, `value = "$(efemerides_txt)"`, con recorte automático de textos largos) combinando **2 calendarios TXT** (`Fecha,Tipo_Fecha,Nombre`: `ayudante.data/calendario_eventos.txt` general + `ayudante.data/calendario_personal.txt` personal, con migración automática desde `.csv`). Soporta 3 tipos: **`H`** (histórico `d-m-y`, anual con `(N años)`), **`R`** (recurrente `d-m`, anual) y **`P`** (puntual `d-m-y`, solo ese año). El menú principal incluye tildes UTF-8 para validar su tolerancia en Vulcan 11. Opera con **3 bloques ordenados** (`Configuración → Visualización → Creación`) y una regla estricta sobre la red:

1. **Bloque `Configuración`:**
   - **`Configurador de Rutas`** (`configurador_rutas.lava` `v4.5`, modo `RUTAS`):
     - **`Bienvenida (Asistente)`** (`cfg_bienvenida`): crea árbol local (`geo\01_BD_CANALETAS`, `geo\02_BD_SONDAJES`, `geo\08_ESTRUCTURAS_MAYORES`, `cavidades\`, `planes\`), **pide cumpleaños** (`calendario_personal.txt`: `DD/MM`=`R`, `DD/MM/AAAA`=`H`) y auto-detecta Geología en red.
     - **`Carpetas en RED`** (`cfg_red`), **`Carpetas Locales`** (`cfg_local`) y **`Vínculos Simbólicos`** (`mklink /J`).
   - **`Gestión de Planes`** (`configurador_rutas.lava` `v4.5`, modo `PLANES` directo):
     - **`Lista de Planes`** (`cfg_planes_menu`): muestra **`PLAN_ACTUAL` (solo `TRIM`, nunca `BUDGET` ni `FC`)**, **estado de importación** en cada ítem y conteo de planes listos para `Conciliar BE`. Permite **Agregar e Importar**, **Marcar como Plan Actual (solo TRIM)** y **Eliminar** (limpieza integral local + layers DGD, sin tocar la red). *(Sin botones `Editar Plan` ni `Re-importar Plan`.)*
     - **`Agregar e Importar Plan`** (`cfg_plan_edit` en **3 bloques**, sin `Nombre Sugerido`):
       1. **`Nombre del Plan`** (editable en 3 partes: `BUDGET`/`FC`/`TRIM` + `2026`/`2027` + mes `00..12` deshabilitado en `BUDGET`) + botón **`Actualizar Carpetas Locales`** (`btn_act_locales`).
       2. **`Carpeta Origen con Autodetección (Red)`** (ruta base + Sólidos/Ejes/CWH en red).
       3. **`Carpetas Locales según Nombre del Plan`** (`solidos.tri`, `ejes.tri`, `<PLAN>_cwh_bd.csv`) + botones **`Guardar e Importar`** (`$::IMP_PLAN_AUTO`) y **`Solo Guardar`**.
2. **Bloque `Visualización` (Solo local — NUNCA modifica la red; 3 botones):**
   - **`Actualizar desde la Red`** (`act_red_menu`):
     1. **`Descargar (desde la Red)`** (`descargar.lava` `v1.8`): selector **`combobox` de Plan** (preselecciona `PLAN_ACTUAL`, soporta cualquier plan registrado) en 2 pasos (`descargar_plan` → `descargar_sel`), sincroniza `.arch_d` → `ejes.tri` **reescribiendo cabecera `FMT_4` al nombre de layer estandarizado `<PLAN>_<MODELO>`** y `.00t` → `solidos.tri` (`utime`), carga en Vulcan desde la **copia local** y muestra últimos 10 registros de `log_cambios.csv`.
     2. **Topografías 2027 R5** (`topos_2027_r5.lava`).
     3. **Cavidades `.00t`** (`actualizar_cavidades.lava` `v1.4`).
     4. **Geología** (`geologia_generico.lava` `v2.0`): **3 checkboxes** (`Canaletas`, `Sondajes`, `Estructuras Mayores` por `mtime`) y **2 botones** (`Actualizar` / `Actualizar y Cargar`).
     5. **Puntos CSV:** `Tarugos` y `Q_Barton` (`importar_csv_generico.lava`).
   - **`Visualizar Bloque`** (`visualizar_por_bloque.lava` `v4.3`): recarga `config_rutas.txt` en cada ciclo, lista **únicamente planes en `PLANES_LISTA` con `inventario_bloques.csv`**, incluye opción **`-- TODOS --`** en `Modelo` (panel 2/3) y `Bloque` (panel 3/3) con `bbox`/métricas combinadas, limpieza sin `"*"`, auto-importación `.dwg`, log de tiempos, cortes `VIEW_SEC_CREATE`, Geología `±50 m` y avances on-demand.
   - **`Conciliar Planes (Adherencia)`** (`conciliar_planes.lava` `v1.2` + `pintar_copias_conc.py` `v1.0`): opera exclusivamente sobre **sólidos `BE`** (`Es_BE = 1` en `planes/<PLAN>/inventario_solidos.csv`) de `2..N` planes importados.
     - **Filtro efectivo en 2 pasos (`conciliar_sel_mod` → `conciliar_sel`):** elige primero `Modelo` y luego muestra únicamente los **bloques de ese modelo con `Nombre_Amistoso`** (orden numérico por `BK`) o los **meses con `Ton_BE > 0`** en ese modelo.
     - **Memoria de sesión:** recuerda última selección de `Plan Base`, `Comparar con`, checkboxes `CSV` / `Matriz Pivote` / `3D`, selectores de color y `Modelo`.
     - **KPIs duales en todos los modos:** **`Adherencia Estricta`** (`sum(min(Ton_Base, Ton_Real) en EN_MES) / sum(Ton_Base)`, sin que reemplazos inflen el indicador) + **`Cumplimiento Total Ton`** (`sum(Ton_Real) / sum(Ton_Base)`) + adherencia por bloques.
     - **CSV detalle + Matriz Pivote opcional (`ayudante.data/conciliaciones/`):**
       - Modo 1 (`Comparar Bloque`): `adherencia_<mod>_<blk>_<ts>.csv` (línea de tiempo mes a mes: `EN_MES`/`PARCIAL`/`SOLO_BASE`/`SOLO_REAL`) + `_pivote.csv` (`Plan × Mes`).
       - Modo 2 (`Comparar Mes`): `adherencia_<mod>_<YYYY-MM>_<ts>.csv` (3 grupos directos sobre `M`: **`EN_MES`**, **`NO_SALIO`**, **`ENTRO`** con subcaso destino/origen) + `_pivote.csv` (`Bloque × Mes`).
       - Modo 3 (`Comparar Modelos`): `adherencia_modelos_<mod>_<base>_vs_<cmp>_<ts>.csv` (ranking `|ΔTon| + |ΔMeses|*1000`) + `_pivote.csv` (`Bloque × Mes`).
     - **Copia local en subcarpetas + coloreado 3D opcional (NUNCA altera `.00t` originales):**
       - Modo 1 (`Comparar Bloque`): subcarpetas **`01_BASE/`** y **`02_REAL/`**; color elegible (**`Por Mes (alh.scd)`** o **`Por Estado (SOLO_BASE/EN_MES/SOLO_REAL)`**).
       - Modo 2 (`Comparar Mes`): subcarpetas **`01_EN_MES/`**, **`02_SOLO_BASE_NO_SALIO/`**, **`03_SOLO_REAL_ENTRO/`**; color elegible (**`Por Estado`** o **`Por Bloque`**).
       - Modo 3 (`Comparar Modelos`): Top 15 diferencias/par en subcarpetas por estado (`MISMO_MES`, `ADELANTADO`, `ATRASADO`, `AGREGADO`, `ELIMINADO`).
       - Estampa atributos `CONC_*` (`vulcan::tri_attributes`), genera `leyenda_colores.csv` (rutas relativas con subcarpeta) e invoca `pintar_copias_conc.py` si hay SDK Python de Vulcan.
3. **Bloque `Creación` (Escribe en la red / BD compartida — SIEMPRE con LOG):**
   - **`Publicar (hacia la Red)`** (`publicar.lava` `v2.9`): selector **`combobox` de Plan** (preselecciona `PLAN_ACTUAL`, soporta cualquier plan registrado) en 3 pasos (`publicar_plan` → `publicar_modelo` → `publicar_bloque` con `Nombre_Amistoso`), exige layer del plan seleccionado, **chequeo previo de conflicto en red (`mtime` compatible con `<PLAN>_<MODELO>.arch_d` local + último log ajeno)**, archivado seguro a temporal, preview diff `POLHED` (`+`/`*`/`-`) + confirmación, backup `_vN`, sync `utime` y log en `log_cambios.csv` extendido con `Plan` y `Modelo`.
   - *Futuro:* **`Cepedeitor (Auditar Bloques)`** (`fut_cepedeitor`), **`Onimus Prime (Asociación Geológica)`** (`fut_onimus`), **`NailBox (Revisión Geomecánica)`** (`fut_nailbox`), **`Alvarito (Generar Plan)`** (`fut_alvarito`).
4. **Motor de Importación e Inventario** (`generar_inventario.lava` `v4.3`): soporta `$::IMP_PLAN_AUTO` (respeta exactamente el `Nombre del Plan` del usuario en carpetas y layers `<PLAN>_<MODELO>` / `RESUMEN_<PLAN>`), guarda **`<PLAN>_cwh_bd.csv`** tanto en `ayudante.data/planes/<PLAN>/` como en `<BASE_LOCAL>\planes\<PLAN>\`, extrae `bbox` XYZ de polilíneas `.arch_d` y rellena cotas automáticas `(zmin-zmax)` cuando no hay sólidos `BE`.

---

## 2. Distribución, Compilación y Versión Oficial de Vulcan
- **Versión oficial en entorno laboral:** **Maptek Vulcan 11** (compatible también con Vulcan 12).
- **En PC laboral con Maptek Vulcan 11 (sin Git):** ejecutar **`scripts\actualizar_superseba.bat`** (o `scripts\actualizar_superseba.bat v2.6-estable`), que baja desde GitHub vía PowerShell sin token, copia `.lava`/`.py`/`.gpan`/`calendario_eventos.txt`, limpia `calendario_eventos.csv`, `actualizar_planes.lava` y `subidor.lava` obsoletos, conserva `config_rutas.txt`/`calendario_personal.txt`/logs/`planes/`, compila `ayudante_paneles.gpan` (`v2.7`) → `.cgp` dentro de `ayudante.data\` con `pc.exe` y se auto-actualiza si cambió.
- **Tags en GitHub:** `v1.0-estable`, `v1.2`, `v1.3`, `v1.3.1`, `v1.3.2`, `v1.3.3`, `v1.3.4`, `v1.3.5`, `v2.0-estable`, `v2.0r1-estable`, `v2.1-estable`, `v2.3-estable`, `v2.5-estable`, `v2.6-estable`.

---

## 3. Hallazgos Técnicos y Convenciones Verificadas
- **Documentación oficial en GitHub:** `documentacion/File_html/File/` (`Lava/`, `Macro/`, `Python/`) y `documentacion/View_html/View/CreateSection.htm`.
- **Reglas críticas Maptek Vulcan 11:** nunca usar `Lava::Show()` con `%`; usar `"Triangulation"->new($ruta)` con `use Macro;`; `vulcan::tri_attributes` está disponible en Lava para atributos de `.00t`, mientras `set_colour()`/`set_rgb()` pertenecen a `maptek.vulcan.triangulation` (Python). Paneles GPAN planos (`combobox` usa `read_only = true;`, `editbox` usa `readonly = true;`, `statictext` multilínea usa `value = "$(var)"; wrap = true;`, `enable = "$(rad_tipo_budget)!1"`).
- **Reglas `PLAN (n)` y `PLAN_ACTUAL`:** `PLANES_MIGRADOS=1` + `PLAN_ACTUAL=<TRIM>` + `PLANES_LISTA=<PLAN1>,<PLAN2>,...` + claves `PLAN_<PLAN>_{TIPO,BASE_RED,EJES_RED,EJES_LOCAL,SOLIDOS_RED,SOLIDOS_LOCAL,CWH_CSV,CWH_LOCAL}`. Opcional: `ALH_SCD=<ruta\a\alh.scd>` en `config_rutas.txt` para lectura de paleta de meses en Conciliar Planes.
- **Reglas de codificación:** todos los módulos en `scripts/ayudante.data/*.lava` terminan en `1;`; `ayudante.lava` limpia `$! = 0; $@ = "";` antes de `do $ruta`; usar `return 1 if caller;` antes de `exit 0` en módulos invocables por `do`.

---

## 4. Lista de Pendientes (Hoja de Ruta)
1. **Compilar y validar `v2.6-estable` en Maptek Vulcan 11:** ejecutar `scripts\actualizar_superseba.bat` (recompila `ayudante_paneles.gpan` `v2.7` → `.cgp` con `pc.exe` y limpia `actualizar_planes.lava`/`subidor.lava`) y validar:
   - Menú `SuperSeba 2027 - v2.6-estable`: **efemérides en `statictext` multilínea (hoy + 7 días, sin `-2`)**, textos recortados y **renderizado de tildes** en panel principal.
   - `Gestión de Planes`: 3 bloques (sin `Nombre Sugerido`), sin botones `Editar Plan` / `Re-importar Plan`, y creación de **`<PLAN>_cwh_bd.csv`** en `ayudante.data/planes/<PLAN>/` y carpeta local del plan.
   - `Descargar` (`descargar.lava`) importando layers con nombre estandarizado **`<PLAN>_<MODELO>`** y `Publicar` (`publicar.lava`) con chequeo de conflictos.
   - `Visualizar Bloque`: opción **`-- TODOS --`** en `Modelo` (2/3) y `Bloque` (3/3).
   - `Conciliar Planes (Adherencia)`: filtro en 2 pasos, grupos `EN_MES`/`NO_SALIO`/`ENTRO`, KPIs duales, CSV detalle + Matriz Pivote, memoria de selección y copias 3D en subcarpetas.
   - Verificar en Vulcan 11 si `pintar_copias_conc.py` encuentra `maptek.vulcan.triangulation` (y si no, validar el fallback de atributos `CONC_*` + `leyenda_colores.csv`).
2. **`Cepedeitor (Auditar Bloques)`:** recorredor interactivo de `(SIN_BLOQUE)` con sugerencia XYZ y herramientas de diseño.
3. **`Onimus Prime (Asociación Geológica)`:** curaduría geológica por bloque en CSV compartido (`08_ESTRUCTURAS_MAYORES`, sondajes, canaletas, vetas, fallas, diques).
4. **`NailBox (Revisión Geomecánica)`:** asociación de cavidades, `Q_Barton`, `Tarugos`, fortificación y riesgos (`RIESGO_GEO1/2`).
5. **`Alvarito (Generar Plan)`:** emisión de sólidos `.00t` y líneas `.arch_d` limpios para Corto Plazo (`alh.scd` + LOG en red).
6. **Importaciones adicionales:** `.arch_d` de *Proyectos*, *Troyas* y *Rutas*, y sincronización opcional de estándares Vulcan (`.scd`, `.pcd`, `.sdf.spec`).
