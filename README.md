# Proyecto `vulcan-lava` — **`SuperSeba`** (`scripts/ayudante.lava`)

Suite modular en **Lava (Perl de Maptek Vulcan) + GPAN** para planificación minera (LP / MP / CP), visualización integrada por `Modelo`/`Bloque`, control de cambios con `backup/` + `log_cambios.csv`, y gestión **Multi-Plan (`BUDGET`, `FORECAST`, `TRIMESTRAL`)**.

> Para retomar el contexto completo, convenciones técnicas, paleta Vulcan (`alh.scd`) y hoja de ruta en **Antigravity Web**, ver [CONTEXTO_PROYECTO.md](CONTEXTO_PROYECTO.md).

## Flujo de trabajo (Antigravity Web + Vulcan local)
1. Editar y versionar el código en **GitHub / Antigravity Web** (`main`, tags `v1.0-estable`, `v1.2`, ...).
2. En un PC con Maptek Vulcan 12, descomprimir el repositorio y ejecutar **`scripts\publicar.bat`**:
   - Compila `scripts\ayudante.data\ayudante_paneles.gpan` → `ayudante_paneles.cgp` usando `pc.exe`.
   - Empaqueta **`scripts\SuperSeba_dist.zip`** (solo producto: `ayudante.lava` + `ayudante.data\*.lava` + `ayudante_paneles.cgp`, sin `config_rutas.txt`, logs ni inventarios personales).

## Estructura del repositorio
- **`scripts/`** (raíz del producto):
  - `ayudante.lava` (`v3.9`): Orquestador **`SuperSeba`** (bloques `Configurar → Visualizar → Crear`, botones sin números, 100% GPAN).
  - `publicar.bat`: Compilador GPAN + generador de `SuperSeba_dist.zip`.
  - `limites_minas.lava` (`v1.6`) y `limites_bloques.lava` (`v1.4`): Scripts independientes de límites en cota `Z=2500` (+ `Min_Z`/`Max_Z` en bloques).
  - **`ayudante.data/`**: Módulos `.lava`, GPAN e inventarios:
    - `ayudante_paneles.gpan` (`v1.19`) + `ayudante_paneles.cgp`.
    - `configurador_rutas.lava` (`v3.1`), `generar_inventario.lava` (`v2.2`), `actualizar_cavidades.lava` (`v1.1`, port nativo en Lava de `nuevo_sol` sin Python ni `rutas.txt`), `actualizar_planes.lava` (`v1.4`), `visualizar_por_bloque.lava` (`v2.16`), `subidor.lava` (`v2.5`), `topos_2027_r5.lava` (`v5.3`), `geologia_generico.lava` (`v1.5`), `importar_csv_generico.lava` (`v1.7`).
- **`ejemplos/`**: Scripts de referencia pendientes de portar (`megajoint.lava`, `limpiador.py`, `interpretar_arch_d.py`, `compila_sabana_v6.3.py`, `cortes_y_mas.lava`, `lista_budget.txt`).
- **`documentacion/`**: Documentación oficial HTML de Maptek Vulcan (`File_html/File/Lava/`, `Macro/`, `Python/` y `View_html/View/CreateSection.htm`).
- **`.agents/rules/`**: Reglas de desarrollo (`lava-vulcan.md`).
