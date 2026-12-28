# Proyecto `vulcan-lava` — **`SuperSeba 2027`** (`v2.0-estable`)

Suite modular en **Lava (Perl de Maptek Vulcan) + GPAN** para planificación minera (LP / MP / CP), visualización integrada por `Modelo`/`Bloque`, control de cambios con `backup/` + `log_cambios.csv`, y gestión dinámica **`PLAN (n)`** (`1..N` planes: `BUDGET_YYYY`, `FC_YYYY_MM`, `TRIM_YYYY_MM`).

> Para retomar el contexto completo, convenciones técnicas, paleta Vulcan (`alh.scd`) y hoja de ruta en **Antigravity Web**, ver [CONTEXTO_PROYECTO.md](CONTEXTO_PROYECTO.md).

## Flujo de trabajo (Antigravity Web + Vulcan local)
1. Editar y versionar el código en **GitHub / Antigravity Web** (`main`, tags `v1.0-estable`, `v1.2`, ..., `v2.0-estable`).
2. En el PC con **Maptek Vulcan 11** *(versión oficial en entorno laboral; compatible también con Vulcan 12)*, sin necesidad de instalar Git ni tokens:
   - **Actualización directa (`scripts\actualizar_superseba.bat`):** descarga `main` desde el repositorio público vía PowerShell, actualiza los `.lava`/`.gpan`/`.cgp` y `calendario_eventos.csv` **sin tocar** `config_rutas.txt`, `calendario_personal.csv`, logs ni `planes\`, compila `ayudante_paneles.gpan` → `.cgp` con `pc.exe` dentro de `ayudante.data\` y se **auto-actualiza** si hubo cambios en el `.bat`. También admite **arrastrar y soltar** un `.zip` descargado manualmente desde el navegador.

## Estructura del repositorio
- **`scripts/`** (raíz del producto limpio):
  - `ayudante.lava` (`v5.0`, **`SuperSeba 2027 - v2.0-estable`**): Orquestador con **Efeméride del día dual** (`calendario_eventos.csv` + `calendario_personal.csv`), bloques `Configurar → Visualizar → Crear`, 100% GPAN.
  - `actualizar_superseba.bat`: Actualizador 1-clic desde GitHub sin Git ni token (PowerShell) + compilador GPAN (Vulcan 11) + auto-actualización.
  - **`ayudante.data/`**: Módulos `.lava`, GPAN y calendarios:
    - `ayudante_paneles.gpan` (`v2.0`) + `ayudante_paneles.cgp` *(recompilar en Windows con `actualizar_superseba.bat`)* + `calendario_eventos.csv` *(+ `calendario_personal.csv` local del usuario)*.
    - `configurador_rutas.lava` (`v4.0`, Bienvenida con cumpleaños personal + gestor dinámico **`PLAN (n)`** con fórmulas estrictas `BUDGET_YYYY`, `FC_YYYY_MM`, `TRIM_YYYY_MM` [MM `00..12`] y migración legacy automática).
    - `generar_inventario.lava` (`v4.0`, selector dinámico **`PLAN (n)`** en 2 paneles, índice `planes/planes_index.csv`, filtro modelos válidos, `FMT_4`, normalizador fechas CWH, `.7z`/`.zip`, `.xlsx` hoja `BD`, `RESUMEN_<PLAN>`).
    - `visualizar_por_bloque.lava` (`v4.0`, selector dinámico **`PLAN (n)`** `vis_plan`, `Limpiar pantalla` y respaldo de ejes sin `"*"`, auto-import `.dwg` faltantes y log de tiempos `visualizar_bloque.log`).
    - `actualizar_cavidades.lava` (`v1.4`, solo modelos válidos sin subcarpetas desde `config_rutas.txt`, backup desmarcado, `octurbe => 10`, umbral `0.65` y limpieza de duplicados/obsoletos locales).
    - `actualizar_planes.lava` (`v1.4`), `subidor.lava` (`v2.5`), `topos_2027_r5.lava` (`v5.3`), `geologia_generico.lava` (`v1.5`), `importar_csv_generico.lava` (`v1.7`).
- **`ejemplos/`**: Scripts de referencia (`megajoint.lava`, `limpiador.py`, `interpretar_arch_d.py`, `compila_sabana_v6.3.py`, `nuevo_sol.py`, `cortes_y_mas.lava`, `lista_budget.txt`).
- **`documentacion/`**: Documentación oficial HTML de Maptek Vulcan (`File_html/File/Lava/`, `Macro/`, `Python/` y `View_html/View/CreateSection.htm`).
- **`.agents/rules/`**: Reglas de desarrollo (`lava-vulcan.md`).
