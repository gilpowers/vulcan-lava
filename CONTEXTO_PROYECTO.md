# Contexto y Estado del Proyecto `vulcan-lava` — **`SuperSeba 2027`** (`v2.1-estable`)

Documento maestro para retomar el desarrollo en **Antigravity Web** o en cualquier sesión nueva partiendo directamente desde GitHub (`https://github.com/gilpowers/vulcan-lava`).

---

## 1. Filosofía Operativa y Bloques de `SuperSeba 2027`
`SuperSeba 2027` (`scripts/ayudante.lava` `v5.2`) muestra arriba la **Efeméride del día** combinando **2 calendarios** (`ayudante.data/calendario_eventos.csv` general + `ayudante.data/calendario_personal.csv` personal), opera con **3 bloques ordenados** (`Configurar → Visualizar → Crear`), botones sin números y una regla estricta sobre la red:

1. **Bloque `Configurar`:**
   - **`Configurador de Rutas`** (`configurador_rutas.lava` `v4.2`, modo `RUTAS`):
     - **`Bienvenida (Asistente)`** (`cfg_bienvenida`): crea árbol local (`geo\01_BD_CANALETAS`, `geo\02_BD_SONDAJES`, `geo\08_ESTRUCTURAS_MAYORES`, `cavidades\`, `planes\`), **pide cumpleaños** (`calendario_personal.csv`) y auto-detecta Geología en red.
     - **`Carpetas en RED`** (`cfg_red`), **`Carpetas Locales`** (`cfg_local`) y **`Vínculos Simbólicos`** (`mklink /J`).
   - **`Gestionar Planes`** (`configurador_rutas.lava` `v4.2`, modo `PLANES` directo):
     - **`Lista de Planes`** (`cfg_planes_menu`): muestra **`PLAN_ACTUAL` (solo `TRIM`, nunca `BUDGET` ni `FC`)**, permite **Agregar e Importar**, **Editar**, **Re-importar**, **Marcar como Plan Actual (solo TRIM)** y **Eliminar** (limpieza integral local + layers DGD, sin tocar la red).
     - **`Agregar e Importar Plan`** (`cfg_plan_edit` reordenado): **1) Nombre** (3 partes: `BUDGET`/`FC`/`TRIM` + `2026`/`2027` + mes `00..12` deshabilitado en `BUDGET`), **2) Carpeta Origen con autodetección** (ruta base + Sólidos/Ejes/CWH en red) y **3) Carpetas Locales automáticas** (`solidos.tri`, `ejes.tri`, `cwh.csv`) + botones **`Guardar e Importar`** (lanza `generar_inventario.lava` via `$::IMP_PLAN_AUTO`) y **`Solo Guardar`**.
2. **Bloque `Visualizar` (Solo local — NUNCA modifica la red; 3 botones):**
   - **`Actualizar desde la Red`** (`act_red_menu`):
     1. **Plan Actual - Trimestral** (`actualizar_planes.lava` `v1.6`): opera exclusivamente sobre **`PLAN_ACTUAL`**, lee `planes/<PLAN_ACTUAL>/inventario_bloques.csv`, sincroniza `.00t` y **`ejes.tri` local** + últimos 10 registros de `log_cambios.csv`.
     2. **Topografías 2027 R5** (`topos_2027_r5.lava`).
     3. **Cavidades `.00t`** (`actualizar_cavidades.lava` `v1.4`).
     4. **Geología** (`geologia_generico.lava` `v2.0`): **3 checkboxes** (`Canaletas`, `Sondajes`, `Estructuras Mayores`) y **2 botones** (`Actualizar` solo local y `Actualizar y Cargar`). `08_ESTRUCTURAS_MAYORES` usa lógica tipo `nuevo_sol` adaptada a **nombre referencial + fecha por atributos (`mtime`/`stat`)**, preservando fecha con `utime` y limpiando duplicados obsoletos (`.00t` / `.arch_d`).
     5. **Puntos CSV:** `Tarugos` y `Q_Barton` (`importar_csv_generico.lava`).
   - **`Visualizar Bloque`** (`visualizar_por_bloque.lava` `v4.2`): recarga `config_rutas.txt` en cada ciclo, lista **únicamente planes en `PLANES_LISTA` con `inventario_bloques.csv`** y depura carpetas huérfanas/legacy (`BUDGET/`, `FC/`, `TRIM/`). Incluye limpieza sin `"*"`, auto-importación `.dwg`, log de tiempos, cortes `VIEW_SEC_CREATE`, Geología `±50 m` y avances on-demand.
   - **`Conciliar Planes (Adherencia)`** (`conciliar_planes.lava` `v1.0`): opera exclusivamente sobre **sólidos `BE`** (`Es_BE = 1` en `planes/<PLAN>/inventario_solidos.csv`) de `1..N` planes importados. **3 modos:** `Comparar Bloque` (todos los meses con `Ton_BE > 0` + inicio/principal), `Comparar Mes` (bloques con `Ton_BE > 0`) y `Comparar Modelos` (ranking por `|Δ Ton_BE| + |Δ Meses|*1000`, `Δ Oz_Au`). Salida triple: **panel resumen + consola**, **CSV automático** y **carga 3D opcional en Vulcan**.
3. **Bloque `Crear` (Escribe en la red / BD compartida — SIEMPRE con LOG):**
   - **`Modificar un Diseno`** (`subidor.lava` `v2.7`): opera exclusivamente sobre **`PLAN_ACTUAL` (solo `TRIM`)**, lee `planes/<PLAN_ACTUAL>/inventario_bloques.csv` + `inventario_objetos.csv`, exige pertenencia/prefijo `<PLAN_ACTUAL>_` al detectar la layer en Vulcan, archiva `.arch_d` (`ignore`), diff `POLHED`, backup y `log_cambios.csv`.
   - *Futuro:* **`Cepedeitor (Auditar Bloques)`** (`fut_cepedeitor`), **`Onimus Prime (Asociacion Geologica)`** (`fut_onimus`), **`NailBox (Revision Geomecanica)`** (`fut_nailbox`), **`Alvarito (Generar Plan)`** (`fut_alvarito`).
4. **Motor de Importación e Inventario** (`generar_inventario.lava` `v4.2`): soporta `$::IMP_PLAN_AUTO` (llamada directa desde `Gestionar Planes`), extrae coordenadas XYZ (`$s->coordinates()`) de polilíneas `.arch_d` para completar `bbox`, y rellena automáticamente `Base_Z`/`Techo_Z`, `Nivel_Inf`/`Nivel_Sup`, `Topos_Sugeridas` y `Nombre_Amistoso` **solo con cotas `(zmin-zmax)`** cuando no hay sólidos `BE`.

---

## 2. Distribución, Compilación y Versión Oficial de Vulcan
- **Versión oficial en entorno laboral:** **Maptek Vulcan 11** (compatible también con Vulcan 12).
- **En PC laboral con Maptek Vulcan 11 (sin Git):** ejecutar **`scripts\actualizar_superseba.bat`** (o `scripts\actualizar_superseba.bat v2.1-estable`), que baja desde GitHub vía PowerShell sin token, conserva `config_rutas.txt`/`calendario_personal.csv`/logs/`planes/`, copia `calendario_eventos.csv`, compila `ayudante_paneles.gpan` (`v2.2`) → `.cgp` dentro de `ayudante.data\` con `pc.exe` y se auto-actualiza si cambió.
- **Tags en GitHub:** `v1.0-estable`, `v1.2`, `v1.3`, `v1.3.1`, `v1.3.2`, `v1.3.3`, `v1.3.4`, `v1.3.5`, `v2.0-estable`, `v2.0r1-estable`, `v2.1-estable`.

---

## 3. Hallazgos Técnicos y Convenciones Verificadas
- **Documentación oficial en GitHub:** `documentacion/File_html/File/` (`Lava/`, `Macro/`, `Python/`) y `documentacion/View_html/View/CreateSection.htm`.
- **Reglas críticas Maptek Vulcan 11:** nunca usar `Lava::Show()` con `%`; usar `"Triangulation"->new($ruta)` con `use Macro;`; paneles GPAN planos (`combobox` usa `read_only = true;`, `editbox` usa `readonly = true;`, `enable = "$(rad_tipo_budget)!1"` para deshabilitar mes en `BUDGET`); `Lava::Panel->new()` en lugar de `Lava::YesNo`.
- **Reglas `PLAN (n)` y `PLAN_ACTUAL` (`config_rutas.txt` + `ayudante.data/planes/`):**
  - `PLANES_MIGRADOS=1` + `PLAN_ACTUAL=<TRIM>` (restringido a planes `TRIM`, nunca `BUDGET` ni `FC`) + `PLANES_LISTA=<PLAN1>,<PLAN2>,...` + claves `PLAN_<PLAN>_{TIPO,BASE_RED,EJES_RED,EJES_LOCAL,SOLIDOS_RED,SOLIDOS_LOCAL,CWH_CSV,CWH_LOCAL}`.
  - Fórmulas estrictas: `BUDGET_(2026|2027)`, `FC_(2026|2027)_(0[0-9]|1[0-2])`, `TRIM_(2026|2027)_(0[0-9]|1[0-2])`.
  - Rutas locales automáticas: `<BASE_LOCAL>\planes\<PLAN>\solidos.tri`, `ejes.tri`, `cwh.csv`.
- **Estándar de atributos limpios en `.00t` para Corto Plazo (`Alvarito`):** `MODELO`, `BLOQUE`, `VETA`, `METODO`, `TIPO`, `CALIDAD`, `RECATEGORY`, `NIVEL`, `TECHO`, `SAVGWID`, `SHEIGHT`, `TON_RES`, `AU_RES`, `AG_RES`, `ZN_RES`, `NSR`, `OZ_AU`, `RIESGO_GEO1`, `RIESGO_GEO2`, `CONDICION`, `MES_BUDGET`, `MES_FC`, `MES_TRIMESTRAL`, `COMENTARIO_MP`.
- **Reglas de codificación:** todos los módulos en `scripts/ayudante.data/*.lava` terminan en `1;`; `ayudante.lava` limpia `$! = 0; $@ = "";` antes de `do $ruta`; usar `return 1 if caller;` antes de `exit 0` en módulos invocables por `do`.

---

## 4. Lista de Pendientes (Hoja de Ruta)
1. **Compilar y validar `v2.1-estable` en Maptek Vulcan 11:** ejecutar `scripts\actualizar_superseba.bat v2.1-estable` en Windows (recompila `ayudante_paneles.gpan` `v2.2` → `.cgp` con `pc.exe`) y validar:
   - Menú `SuperSeba 2027 - v2.1-estable`: `Configurar` (2 botones), `Visualizar` (3 botones).
   - `Gestionar Planes`: marcar **`Plan Actual` (solo `TRIM`, rechazar `BUDGET`/`FC`)**, `Agregar e Importar Plan` reordenado (1 Nombre → 2 Origen + autodetección → 3 Locales) y `Re-importar`.
   - `Actualizar desde la Red`: orden `Plan → Topografías → Cavidades → Geología → CSV`, `Geología` con 3 checkboxes (+`Estructuras Mayores` por `mtime`) y 2 botones (`Actualizar` / `Actualizar y Cargar`), y sincronización de `ejes.tri` local.
   - `Visualizar Bloque`: sin planes eliminados/fantasmas; cotas automáticas `(zmin-zmax)` en bloques sin `BE` tras re-importar.
   - `Subidor` y `Actualizar Planes`: mostrar `txt_plan_actual`, operar exclusivamente sobre `PLAN_ACTUAL` y exigir layer del plan activo.
   - `Conciliar Planes (Adherencia)`: probar los 3 modos sobre sólidos `BE` (`Comparar Bloque`, `Comparar Mes`, `Comparar Modelos`), CSV exportado y carga 3D opcional.
2. **Próximo lote (`v2.2`) — `Gestionar Planes` (`cfg_plan_edit` en `configurador_rutas.lava` + `ayudante_paneles.gpan`):**
   - **Separar `Nombre Sugerido` vs `Nombre del Plan` (prioridad al nombre del usuario):** actualmente `Auto-detectar` (`btn_autodetectar`) sobrescribe `Tipo`/`Año`/`Mes` y desestima el nombre ingresado manualmente (ej. `FC_2026_09` pisado por `FC_2026_00`).
   - **`Nombre Sugerido` (no editable):** campo `readonly = true` poblado por la autodetección desde la carpeta de Red, acompañado de un botón **`Copiar a Nombre del Plan`** (`btn_copiar_sugerido`) para adoptarlo explícitamente si el usuario lo desea.
   - **`Nombre del Plan` (editable en 3 partes):** mantiene los selectores de `Tipo` (`BUDGET`/`FC`/`TRIM`), `Año` (`2026`/`2027`) y `Mes` (`00..12`), junto con el botón **`Actualizar Carpetas Locales`** (`btn_act_locales`) para recalcular `<BASE_LOCAL>\planes\<PLAN>\{solidos.tri,ejes.tri,cwh.csv}` sin perder la selección manual.
   - **Propagación:** el `Nombre del Plan` definitivo (construido en 3 partes o copiado desde el sugerido) es el que gobierna tanto las carpetas locales como las **layers** a importar en Vulcan (`generar_inventario.lava`).
3. **`Cepedeitor (Auditar Bloques)`:** recorredor interactivo de `(SIN_BLOQUE)` con sugerencia XYZ y herramientas de diseño.
4. **`Onimus Prime (Asociación Geológica)`:** curaduría geológica por bloque en CSV compartido (`08_ESTRUCTURAS_MAYORES`, sondajes, canaletas, vetas, fallas, diques).
5. **`NailBox (Revisión Geomecánica)`:** asociación de cavidades, `Q_Barton`, `Tarugos`, fortificación y riesgos (`RIESGO_GEO1/2`).
6. **`Alvarito (Generar Plan)`:** emisión de sólidos `.00t` y líneas `.arch_d` limpios para Corto Plazo (`alh.scd` + LOG en red).
7. **Importaciones adicionales:** `.arch_d` de *Proyectos*, *Troyas* y *Rutas*, y sincronización opcional de estándares Vulcan (`.scd`, `.pcd`, `.sdf.spec`).
