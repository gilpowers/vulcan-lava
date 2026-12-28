# Contexto y Estado del Proyecto `vulcan-lava` — **`SuperSeba 2027`** (`v2.2-estable`)

Documento maestro para retomar el desarrollo en **Antigravity Web** o en cualquier sesión nueva partiendo directamente desde GitHub (`https://github.com/gilpowers/vulcan-lava`).

---

## 1. Filosofía Operativa y Bloques de `SuperSeba 2027`
`SuperSeba 2027` (`scripts/ayudante.lava` `v5.3`) muestra arriba el resumen de hoy + una **ventana de efemérides de 10 días (`-2` días atrás a `+7` días adelante)** en `listbox` cronológico combinando **2 calendarios** (`ayudante.data/calendario_eventos.csv` general + `ayudante.data/calendario_personal.csv` personal), opera con **3 bloques ordenados** (`Configurar → Visualizar → Crear`) y una regla estricta sobre la red:

1. **Bloque `Configurar`:**
   - **`Configurador de Rutas`** (`configurador_rutas.lava` `v4.3`, modo `RUTAS`):
     - **`Bienvenida (Asistente)`** (`cfg_bienvenida`): crea árbol local (`geo\01_BD_CANALETAS`, `geo\02_BD_SONDAJES`, `geo\08_ESTRUCTURAS_MAYORES`, `cavidades\`, `planes\`), **pide cumpleaños** (`calendario_personal.csv`) y auto-detecta Geología en red.
     - **`Carpetas en RED`** (`cfg_red`), **`Carpetas Locales`** (`cfg_local`) y **`Vínculos Simbólicos`** (`mklink /J`).
   - **`Gestionar Planes`** (`configurador_rutas.lava` `v4.3`, modo `PLANES` directo):
     - **`Lista de Planes`** (`cfg_planes_menu`): muestra **`PLAN_ACTUAL` (solo `TRIM`, nunca `BUDGET` ni `FC`)**, **estado de importación** en cada ítem (`[IMP OK | YYYY-MM-DD]`, `[SOLO SOLIDOS]`, `[SOLO BLOQ]`, `[SIN IMPORTAR]`) y conteo de planes listos para `Conciliar BE`. Permite **Agregar e Importar**, **Editar**, **Re-importar**, **Marcar como Plan Actual (solo TRIM)** y **Eliminar** (limpieza integral local + layers DGD, sin tocar la red).
     - **`Agregar e Importar Plan`** (`cfg_plan_edit` en 4 bloques, prioridad estricta al nombre del usuario):
       1. **`Nombre Sugerido`** (`readonly = true`, poblado por `Auto-detectar` desde Red) + botón **`Copiar a Nombre del Plan`** (`btn_copiar_sugerido`).
       2. **`Nombre del Plan`** (editable en 3 partes: `BUDGET`/`FC`/`TRIM` + `2026`/`2027` + mes `00..12` deshabilitado en `BUDGET`) + botón **`Actualizar Carpetas Locales`** (`btn_act_locales`). **`Auto-detectar` nunca sobrescribe el nombre elegido manualmente.**
       3. **`Carpeta Origen con Autodetección (Red)`** (ruta base + Sólidos/Ejes/CWH en red).
       4. **`Carpetas Locales según Nombre del Plan`** (`solidos.tri`, `ejes.tri`, `cwh.csv`) + botones **`Guardar e Importar`** (`$::IMP_PLAN_AUTO`) y **`Solo Guardar`**.
     - **Migración segura al renombrar:** al cambiar el nombre de un plan existente, intenta migrar `ayudante.data/planes/<OLD>` → `<NEW>` (actualizando `plan_meta.txt`) y `<BASE_LOCAL>\planes\<OLD>` → `<NEW>`, informando el resultado.
2. **Bloque `Visualizar` (Solo local — NUNCA modifica la red; 3 botones):**
   - **`Actualizar desde la Red`** (`act_red_menu`):
     1. **Plan Actual - Trimestral** (`actualizar_planes.lava` `v1.6`): opera exclusivamente sobre **`PLAN_ACTUAL`**, sincroniza `.00t` y `ejes.tri` local + últimos 10 registros de `log_cambios.csv`.
     2. **Topografías 2027 R5** (`topos_2027_r5.lava`).
     3. **Cavidades `.00t`** (`actualizar_cavidades.lava` `v1.4`).
     4. **Geología** (`geologia_generico.lava` `v2.0`): **3 checkboxes** (`Canaletas`, `Sondajes`, `Estructuras Mayores` por `mtime`) y **2 botones** (`Actualizar` / `Actualizar y Cargar`).
     5. **Puntos CSV:** `Tarugos` y `Q_Barton` (`importar_csv_generico.lava`).
   - **`Visualizar Bloque`** (`visualizar_por_bloque.lava` `v4.2`): recarga `config_rutas.txt` en cada ciclo, lista **únicamente planes en `PLANES_LISTA` con `inventario_bloques.csv`**, sin fantasmas. Incluye limpieza sin `"*"`, auto-importación `.dwg`, log de tiempos, cortes `VIEW_SEC_CREATE`, Geología `±50 m` y avances on-demand.
   - **`Conciliar Planes (Adherencia)`** (`conciliar_planes.lava` `v1.1` + `pintar_copias_conc.py` `v1.0`): opera exclusivamente sobre **sólidos `BE`** (`Es_BE = 1` en `planes/<PLAN>/inventario_solidos.csv`) de `2..N` planes importados.
     - **Filtro efectivo en 2 pasos (`conciliar_sel_mod` → `conciliar_sel`):** elige primero `Modelo` y luego muestra únicamente los **bloques de ese modelo con `Nombre_Amistoso`** (orden numérico por `BK`) o los **meses con `Ton_BE > 0`** en ese modelo.
     - **Memoria de sesión:** recuerda última selección de `Plan Base`, `Comparar con`, checkboxes `CSV` / `3D` y `Modelo`.
     - **KPIs multi-plan reales (`-- TODOS LOS DEMAS --`):** calcula e informa adherencia para **todos** los planes comparados en Modos 2 y 3 (no solo el primero).
     - **CSV en subcarpeta dedicada (`ayudante.data/conciliaciones/`):**
       - Modo 1 (`Comparar Bloque`): `adherencia_<modelo>_<bloque>_<timestamp>.csv` (ej. `adherencia_fantasma_bk_1_20261228_144500.csv`).
       - Modo 2 (`Comparar Mes`): `adherencia_<modelo>_<YYYY-MM>_<timestamp>.csv` (ej. `adherencia_peumo_2027-01_20261228_144500.csv`).
       - Modo 3 (`Comparar Modelos`): `adherencia_modelos_<modelo>_<base>_vs_<cmp>_<timestamp>.csv`.
     - **Copia local + coloreado 3D (NUNCA altera los `.00t` originales):**
       - Copia a `<BASE_LOCAL>\conciliaciones\<corrida>\` (o `ayudante.data\conciliaciones\3d_<corrida>\`).
       - **Modo 1 (`Comparar Bloque`):** colorea por **MES** (lee `alh.scd` si está configurado/localizable; respaldo `1..12`).
       - **Modo 2 (`Comparar Mes`):** colorea por **BLOQUE** (paleta contrastada por bloque).
       - **Modo 3 (`Comparar Modelos`):** copia Top 15 mayores diferencias/par y colorea por **ESTADO** (`MISMO_MES=3`, `ADELANTADO=5`, `ATRASADO=2`, `ELIMINADO=1`, `AGREGADO=4`).
       - Estampa atributos `CONC_*` en la copia vía `vulcan::tri_attributes`, genera `leyenda_colores.csv`, intenta aplicar color en disco con `pintar_copias_conc.py` (`maptek.vulcan.triangulation.set_colour`) si hay Python SDK de Vulcan disponible, y carga siempre las **copias** en Vulcan.
3. **Bloque `Crear` (Escribe en la red / BD compartida — SIEMPRE con LOG):**
   - **`Modificar un Diseno`** (`subidor.lava` `v2.7`): opera exclusivamente sobre **`PLAN_ACTUAL` (solo `TRIM`)**, exige pertenencia/prefijo `<PLAN_ACTUAL>_` al detectar la layer en Vulcan, archiva `.arch_d` (`ignore`), diff `POLHED`, backup y `log_cambios.csv`.
   - *Futuro:* **`Cepedeitor (Auditar Bloques)`** (`fut_cepedeitor`), **`Onimus Prime (Asociacion Geologica)`** (`fut_onimus`), **`NailBox (Revision Geomecanica)`** (`fut_nailbox`), **`Alvarito (Generar Plan)`** (`fut_alvarito`).
4. **Motor de Importación e Inventario** (`generar_inventario.lava` `v4.2`): soporta `$::IMP_PLAN_AUTO` (respeta exactamente el `Nombre del Plan` del usuario en carpetas y layers `<PLAN>_<MODELO>` / `RESUMEN_<PLAN>`), extrae `bbox` XYZ de polilíneas `.arch_d` y rellena cotas automáticas `(zmin-zmax)` cuando no hay sólidos `BE`.

---

## 2. Distribución, Compilación y Versión Oficial de Vulcan
- **Versión oficial en entorno laboral:** **Maptek Vulcan 11** (compatible también con Vulcan 12).
- **En PC laboral con Maptek Vulcan 11 (sin Git):** ejecutar **`scripts\actualizar_superseba.bat`** (o `scripts\actualizar_superseba.bat v2.2-estable`), que baja desde GitHub vía PowerShell sin token, copia `.lava`/`.py`/`.gpan`/`.cgp`/`calendario_eventos.csv`, conserva `config_rutas.txt`/`calendario_personal.csv`/logs/`planes/`, compila `ayudante_paneles.gpan` (`v2.3`) → `.cgp` dentro de `ayudante.data\` con `pc.exe` y se auto-actualiza si cambió.
- **Tags en GitHub:** `v1.0-estable`, `v1.2`, `v1.3`, `v1.3.1`, `v1.3.2`, `v1.3.3`, `v1.3.4`, `v1.3.5`, `v2.0-estable`, `v2.0r1-estable`, `v2.1-estable`, *(próximo: `v2.2-estable`)*.

---

## 3. Hallazgos Técnicos y Convenciones Verificadas
- **Documentación oficial en GitHub:** `documentacion/File_html/File/` (`Lava/`, `Macro/`, `Python/`) y `documentacion/View_html/View/CreateSection.htm`.
- **Reglas críticas Maptek Vulcan 11:** nunca usar `Lava::Show()` con `%`; usar `"Triangulation"->new($ruta)` con `use Macro;`; `vulcan::tri_attributes` está disponible en Lava para atributos de `.00t`, mientras `set_colour()`/`set_rgb()` pertenecen a `maptek.vulcan.triangulation` (Python). Paneles GPAN planos (`combobox` usa `read_only = true;`, `editbox` usa `readonly = true;`, `listbox` usa `readonly = true; sort = false;`, `enable = "$(rad_tipo_budget)!1"`).
- **Reglas `PLAN (n)` y `PLAN_ACTUAL`:** `PLANES_MIGRADOS=1` + `PLAN_ACTUAL=<TRIM>` + `PLANES_LISTA=<PLAN1>,<PLAN2>,...` + claves `PLAN_<PLAN>_{TIPO,BASE_RED,EJES_RED,EJES_LOCAL,SOLIDOS_RED,SOLIDOS_LOCAL,CWH_CSV,CWH_LOCAL}`. Opcional: `ALH_SCD=<ruta\a\alh.scd>` en `config_rutas.txt` para lectura de paleta de meses en Conciliar Planes.
- **Reglas de codificación:** todos los módulos en `scripts/ayudante.data/*.lava` terminan en `1;`; `ayudante.lava` limpia `$! = 0; $@ = "";` antes de `do $ruta`; usar `return 1 if caller;` antes de `exit 0` en módulos invocables por `do`.

---

## 4. Lista de Pendientes (Hoja de Ruta)
1. **Compilar y validar `v2.2-estable` en Maptek Vulcan 11:** ejecutar `scripts\actualizar_superseba.bat` (recompila `ayudante_paneles.gpan` `v2.3` → `.cgp` con `pc.exe`) y validar:
   - Menú `SuperSeba 2027 - v2.2-estable`: **efemérides en ventana de 10 días (`-2` a `+7`)** en `lst_efemerides` + resumen de hoy en `txt_efemeride`.
   - `Gestionar Planes`: estado de importación en cada plan (`[IMP OK | YYYY-MM-DD]`), **`Nombre Sugerido` (readonly + `Copiar a Nombre del Plan`)** vs **`Nombre del Plan` (3 partes + `Actualizar Carpetas Locales`)** respetando `FC_2026_09` tras `Auto-detectar`, y migración de carpetas locales al renombrar.
   - `Conciliar Planes (Adherencia)`: filtro en 2 pasos (`Modelo` → `Bloque` con `Nombre_Amistoso` / `Mes`), nombres CSV `adherencia_<mod>_<blk|mes>_<ts>.csv` en `ayudante.data/conciliaciones/`, memoria de selección, KPIs multi-plan, y copia local + coloreado (`Mes` / `Bloque` / `Estado`) sin alterar `.00t` originales.
   - Verificar en Vulcan 11 si `pintar_copias_conc.py` encuentra `maptek.vulcan.triangulation` (y si no, validar el fallback de atributos `CONC_*` + `leyenda_colores.csv`).
2. **`Cepedeitor (Auditar Bloques)`:** recorredor interactivo de `(SIN_BLOQUE)` con sugerencia XYZ y herramientas de diseño.
3. **`Onimus Prime (Asociación Geológica)`:** curaduría geológica por bloque en CSV compartido (`08_ESTRUCTURAS_MAYORES`, sondajes, canaletas, vetas, fallas, diques).
4. **`NailBox (Revisión Geomecánica)`:** asociación de cavidades, `Q_Barton`, `Tarugos`, fortificación y riesgos (`RIESGO_GEO1/2`).
5. **`Alvarito (Generar Plan)`:** emisión de sólidos `.00t` y líneas `.arch_d` limpios para Corto Plazo (`alh.scd` + LOG en red).
6. **Importaciones adicionales:** `.arch_d` de *Proyectos*, *Troyas* y *Rutas*, y sincronización opcional de estándares Vulcan (`.scd`, `.pcd`, `.sdf.spec`).
