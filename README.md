# Proyecto `vulcan-lava` — **`SuperSeba`** (`scripts/ayudante.lava`)

Suite modular en **Lava (Perl de Maptek Vulcan) + GPAN** para planificación minera (LP / MP / CP), visualización integrada por `Modelo`/`Bloque`, control de cambios con `backup/` + `log_cambios.csv`, y gestión **Multi-Plan (`BUDGET`, `FORECAST`, `TRIMESTRAL`)**.

> Para retomar el contexto completo, convenciones técnicas, paleta Vulcan (`alh.scd`) y hoja de ruta en **Antigravity Web**, ver [CONTEXTO_PROYECTO.md](CONTEXTO_PROYECTO.md).

## Flujo de trabajo (Antigravity Web + Vulcan local)
1. Editar y versionar el código en **GitHub / Antigravity Web** (`main`, tags `v1.0-estable`, `v1.2`, ...).
2. En el PC con **Maptek Vulcan 11** *(versión oficial en entorno laboral; compatible también con Vulcan 12)*, sin necesidad de instalar Git ni tokens:
   - **Actualización directa (`scripts\actualizar_superseba.bat`):** descarga `main` desde el repositorio público vía PowerShell, actualiza los `.lava`/`.gpan` **sin tocar** `config_rutas.txt`, logs ni `planes\`, compila `ayudante_paneles.gpan` → `.cgp` con `pc.exe` y genera `SuperSeba_dist.zip`. También admite **arrastrar y soltar** un `.zip` descargado manualmente desde el navegador.
   - **Empaquetado offline (`scripts\publicar.bat`):** compila `scripts\ayudante.data\ayudante_paneles.gpan` → `ayudante_paneles.cgp` y empaqueta **`scripts\SuperSeba_dist.zip`** (solo producto, sin `config_rutas.txt`, logs ni inventarios personales).

## Estructura del repositorio
- **`scripts/`** (raíz del producto limpio):
  - `ayudante.lava` (`v4.2`, **`SuperSeba 2027 - v1.3.5`**): Orquestador con **Efeméride del día** (`calendario_eventos.csv`), bloques `Configurar → Visualizar → Crear`, 100% GPAN.
  - `actualizar_superseba.bat`: Actualizador 1-clic desde GitHub sin Git ni token (PowerShell) + compilador GPAN (Vulcan 11) + generador de `SuperSeba_dist.zip`.
  - `publicar.bat`: Compilador GPAN + generador de `SuperSeba_dist.zip` (incluye `calendario_eventos.csv`).
  - **`ayudante.data/`**: Módulos `.lava`, GPAN y calendario:
    - `ayudante_paneles.gpan` (`v1.23`) + `ayudante_paneles.cgp` + `calendario_eventos.csv`.
    - `configurador_rutas.lava` (`v3.3`, Bienvenida + nombres estándar + auto-detección), `generar_inventario.lava` (`v3.3`, 2 paneles, filtro modelos válidos, `FMT_4`, normalizador fechas CWH, renombrado estándar `.arch_d` `<PLAN>_<MODELO>` + asignación manual, `.7z`/`.zip`, `.xlsx` hoja `BD`, inventario y layer resumen única `RESUMEN_<PLAN>`), `visualizar_por_bloque.lava` (`v3.1`, multi-plan `vis_plan`, `Limpiar pantalla` y respaldo de ejes sin `"*"`, auto-import `.dwg` faltantes y log de tiempos `visualizar_bloque.log`), `actualizar_cavidades.lava` (`v1.4`, solo modelos válidos sin subcarpetas, backup desmarcado, `octurbe => 10`, umbral `0.65` y limpieza de duplicados/obsoletos locales), `actualizar_planes.lava` (`v1.4`), `subidor.lava` (`v2.5`), `topos_2027_r5.lava` (`v5.3`), `geologia_generico.lava` (`v1.5`), `importar_csv_generico.lava` (`v1.7`).
- **`ejemplos/`**: Scripts de referencia (`megajoint.lava`, `limpiador.py`, `interpretar_arch_d.py`, `compila_sabana_v6.3.py`, `nuevo_sol.py`, `cortes_y_mas.lava`, `lista_budget.txt`).
- **`documentacion/`**: Documentación oficial HTML de Maptek Vulcan (`File_html/File/Lava/`, `Macro/`, `Python/` y `View_html/View/CreateSection.htm`).
- **`.agents/rules/`**: Reglas de desarrollo (`lava-vulcan.md`).
