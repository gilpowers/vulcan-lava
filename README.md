# Proyecto `vulcan-lava` — **`SuperSeba 2027`** (`v2.5-estable`)

Suite modular en **Lava (Perl de Maptek Vulcan) + GPAN** para planificación minera (LP / MP / CP), visualización integrada por `Modelo`/`Bloque`, control de cambios (`Descargar / Pull` y `Publicar / Push` con `backup/` + `log_cambios.csv`), gestión dinámica **`PLAN (n)`** (`1..N` planes: `BUDGET_YYYY`, `FC_YYYY_MM`, `TRIM_YYYY_MM`) y conciliación de adherencia `BE`.

> Para retomar el contexto completo, convenciones técnicas, paleta Vulcan (`alh.scd`) y hoja de ruta en **Antigravity Web**, ver [CONTEXTO_PROYECTO.md](CONTEXTO_PROYECTO.md).

## Flujo de trabajo (Antigravity Web + Vulcan local)
1. Editar y versionar el código en **GitHub / Antigravity Web** (`main`, tags `v1.0-estable`, ..., `v2.1-estable`, `v2.3-estable`, `v2.5-estable`).
2. En el PC con **Maptek Vulcan 11** *(versión oficial en entorno laboral; compatible también con Vulcan 12)*, sin necesidad de instalar Git ni tokens:
   - **Actualización directa (`scripts\actualizar_superseba.bat`):** descarga `main` desde el repositorio público vía PowerShell, actualiza los `.lava`/`.py`/`.gpan`/`.cgp` y `calendario_eventos.txt` **sin tocar** `config_rutas.txt`, `calendario_personal.txt`, logs ni `planes\`, compila `ayudante_paneles.gpan` → `.cgp` con `pc.exe` dentro de `ayudante.data\` y se **auto-actualiza** si hubo cambios en el `.bat`. También admite **arrastrar y soltar** un `.zip` descargado manualmente desde el navegador.

## Estructura del repositorio
- **`scripts/`** (raíz del producto limpio):
  - `ayudante.lava` (`v5.5`, **`SuperSeba 2027 - v2.5-estable`**): Orquestador con **ventana de Efemérides de 10 días (`-2` a `+7` días)** y calendarios TXT (`H` histórico anual + años, `R` recurrente anual, `P` puntual de un año), bloques `Configurar → Visualizar → Crear`, 100% GPAN.
  - `actualizar_superseba.bat`: Actualizador 1-clic desde GitHub sin Git ni token (PowerShell) + copia de `.lava`/`.py`/`.gpan`/`calendario_eventos.txt` + compilador GPAN (Vulcan 11) + auto-actualización.
  - **`ayudante.data/`**: Módulos `.lava`, helper `.py`, GPAN y calendarios:
    - `ayudante_paneles.gpan` (`v2.6`) *(se compila a `ayudante_paneles.cgp` en Windows con `actualizar_superseba.bat`)* + `calendario_eventos.txt` *(+ `calendario_personal.txt` local del usuario, con migración automática desde `.csv`)*.
    - `configurador_rutas.lava` (`v4.4`): `cfg_bienvenida` (`calendario_personal.txt`: `DD/MM`=`R`, `DD/MM/AAAA`=`H`), `cfg_plan_edit` con **`Nombre Sugerido` (readonly + `Copiar a Nombre del Plan`)** vs **`Nombre del Plan` (editable 3 partes + `Actualizar Carpetas Locales`)**, **estado de importación** en Lista de Planes y **migración de carpetas locales** al renombrar.
    - `actualizar_planes.lava` (`v1.7`): **`Descargar / Pull (desde la Red)`** con selector de **Plan**, sincronización a `ejes.tri`/`solidos.tri` (`utime`), carga en Vulcan desde copia local y vista de últimos 10 registros de `log_cambios.csv`.
    - `subidor.lava` (`v2.8`): **`Publicar / Push (hacia la Red)`** con selector de **Plan**, `Nombre_Amistoso`, **chequeo de conflicto**, archivado temporal seguro, preview diff `POLHED`, backup `_vN`, sync `utime` y log extendido con `Plan` y `Modelo`.
    - `conciliar_planes.lava` (`v1.2`) + `pintar_copias_conc.py` (`v1.0`): filtro en 2 pasos, 3 grupos reales en mes (`EN_MES`/`NO_SALIO`/`ENTRO`), línea de tiempo por bloque, KPIs duales (`Adh Estricta` + `Cump Total`), **CSV detalle + Matriz Pivote**, y **copias 3D en subcarpetas** con color elegible.
    - `generar_inventario.lava` (`v4.2`): `$::IMP_PLAN_AUTO`, bbox XYZ desde `.arch_d`, cotas automáticas `(zmin-zmax)` sin sólidos `BE`, `planes/planes_index.csv`, `RESUMEN_<PLAN>`.
    - `visualizar_por_bloque.lava` (`v4.2`): selector dinámico **`PLAN (n)`** recargado en cada ciclo, sin planes fantasma, auto-import `.dwg`, cortes `VIEW_SEC_CREATE` y log de tiempos.
    - `actualizar_cavidades.lava` (`v1.4`), `topos_2027_r5.lava` (`v5.3`), `geologia_generico.lava` (`v2.0`, 3 checkboxes + `Estructuras Mayores` por `mtime`), `importar_csv_generico.lava` (`v1.7`).
- **`ejemplos/`**: Scripts de referencia vigentes (`megajoint.lava`, `limpiador.py`, `interpretar_arch_d.py`, `compila_sabana_v6.3.py`, `cortes_y_mas.lava`).
- **`documentacion/`**: Documentación oficial HTML de Maptek Vulcan (`File_html/File/Lava/`, `Macro/`, `Python/` y `View_html/View/CreateSection.htm`).
- **`.agents/rules/`**: Reglas de desarrollo (`lava-vulcan.md`).
