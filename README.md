# Proyecto `vulcan-lava` — **`SuperSeba`** (`scripts/ayudante.lava`)

Suite modular en **Lava (Perl de Maptek Vulcan) + GPAN** para planificación minera (LP / MP / CP), visualización integrada por `Modelo`/`Bloque`, control de cambios con `backup/` + `log_cambios.csv`, y gestión **Multi-Plan (`BUDGET`, `FORECAST`, `TRIMESTRAL`)**.

> Para retomar el contexto completo, convenciones técnicas, paleta Vulcan (`alh.scd`) y hoja de ruta en **Antigravity Web**, ver [CONTEXTO_PROYECTO.md](CONTEXTO_PROYECTO.md).

## Flujo de trabajo (Antigravity Web + Vulcan local)
1. Editar y versionar el código en **GitHub / Antigravity Web** (`main`, tags `v1.0-estable`, `v1.2`, ...).
2. En el PC con **Maptek Vulcan 11** *(versión oficial en entorno laboral; compatible también con Vulcan 12)*, sin necesidad de instalar Git ni tokens:
   - **Actualización directa (`scripts\actualizar_superseba.bat`):** descarga `main` desde el repositorio público vía PowerShell, actualiza los `.lava`/`.gpan` **sin tocar** `config_rutas.txt`, logs ni `planes\`, compila `ayudante_paneles.gpan` → `.cgp` con `pc.exe` y genera `SuperSeba_dist.zip`. También admite **arrastrar y soltar** un `.zip` descargado manualmente desde el navegador.
   - **Empaquetado offline (`scripts\publicar.bat`):** compila `scripts\ayudante.data\ayudante_paneles.gpan` → `ayudante_paneles.cgp` y empaqueta **`scripts\SuperSeba_dist.zip`** (solo producto, sin `config_rutas.txt`, logs ni inventarios personales).

## Estructura del repositorio
- **`scripts/`** (raíz del producto):
  - `ayudante.lava` (`v3.9`): Orquestador **`SuperSeba`** (bloques `Configurar → Visualizar → Crear`, botones sin números, 100% GPAN).
  - `actualizar_superseba.bat`: Actualizador 1-clic desde GitHub sin Git ni token (PowerShell) + compilador GPAN + generador de `SuperSeba_dist.zip`.
  - `publicar.bat`: Compilador GPAN + generador de `SuperSeba_dist.zip`.
  - `limites_minas.lava` (`v1.6`) y `limites_bloques.lava` (`v1.4`): Scripts independientes de límites en cota `Z=2500` (+ `Min_Z`/`Max_Z` en bloques).
  - **`ayudante.data/`**: Módulos `.lava`, GPAN e inventarios:
    - `ayudante_paneles.gpan` (`v1.20`) + `ayudante_paneles.cgp`.
    - `configurador_rutas.lava` (`v3.2`, Bienvenida + auto-detección), `generar_inventario.lava` (`v3.0`, 2 paneles, `.arch_d`, `.7z`/`.zip`, `.xlsx` hoja `BD`, layer `RESUMEN_<PLAN>`), `actualizar_cavidades.lava` (`v1.2`, solo modelos válidos sin subcarpetas), `actualizar_planes.lava` (`v1.4`), `visualizar_por_bloque.lava` (`v2.16`), `subidor.lava` (`v2.5`), `topos_2027_r5.lava` (`v5.3`), `geologia_generico.lava` (`v1.5`), `importar_csv_generico.lava` (`v1.7`).
- **`ejemplos/`**: Scripts de referencia pendientes de portar (`megajoint.lava`, `limpiador.py`, `interpretar_arch_d.py`, `compila_sabana_v6.3.py`, `cortes_y_mas.lava`, `lista_budget.txt`).
- **`documentacion/`**: Documentación oficial HTML de Maptek Vulcan (`File_html/File/Lava/`, `Macro/`, `Python/` y `View_html/View/CreateSection.htm`).
- **`.agents/rules/`**: Reglas de desarrollo (`lava-vulcan.md`).
