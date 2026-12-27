# Proyecto `vulcan-lava` (`ayudante.lava`)

Espacio de trabajo para centralizar documentación oficial de **Maptek Vulcan (Lava / GPAN)**, scripts de referencia y la suite modular productiva en **Lava (Perl de Vulcan)** + utilidades **Python**.

> Para retomar el contexto completo, decisiones técnicas y lista de pendientes, ver [CONTEXTO_PROYECTO.md](CONTEXTO_PROYECTO.md).

## Estructura de carpetas

- `scripts/`: Raíz limpia del producto (punto de entrada Lava, utilidades Python y `.bat`):
  - `ayudante.lava` (`v3.6`): Único `.lava` en la raíz; menú principal orquestador (`1..6`, solo GPAN).
  - `compilar_gpan.bat`: Compila automáticamente `scripts/data/ayudante_paneles.gpan` → `ayudante_paneles.cgp` con `pc.exe`.
  - `nuevo_sol.py` (`v1.3`) + `rutas.txt` + `updater-ninja.bat`: Sincronizador unidireccional de sólidos ejecutado desde Windows (busca Python 3.7+, filtro `--modelo`, log `nuevo_sol.log`).
  - `launcher_gui.py` (`v2.1`), `launcher.py` y `launcher.bat`: Lanzadores gráfico y de consola para scripts Python.
  - `data/`: Módulos `.lava` secundarios, paneles GPAN e inventarios CSV:
    - `ayudante_paneles.gpan` (`v1.10`) + `ayudante_paneles.cgp` (`15` paneles).
    - `configurador_rutas.lava` (`v2.3`), `actualizar_planes.lava` (`v1.3`), `visualizar_por_bloque.lava` (`v2.9`), `generar_inventario.lava` (`v1.6`), `subidor.lava` (`v2.5`), `topos_2027_r5.lava` (`v5.3`), `geologia_generico.lava` (`v1.5`), `importar_csv_generico.lava` (`v1.6`).
    - `inventario_bloques.csv`, `inventario_solidos.csv`, `inventario_cavidades.csv`, `inventario_objetos.csv`, `inventario_resumen_bloques.csv`.
  - `red_simulada/` *(ignorada en Git)*: Entorno local con copia de archivos de red para pruebas.
- `ejemplos/`: Scripts de referencia pendientes de migrar y datos de planificación:
  - `megajoint.lava`, `alinea-v04b.lava`, `Alinea-v0F3.lava`.
  - `macro_basicos/`: Bloques básicos grabados en Vulcan (`borrar_solidos.lava`, `cargar_layers.lava`, `cargar_tris.lava`, `imp_tribuna.lava`, `juntador.lava`, `separador.lava`, `prueba print consola.lava`).
  - `python/`: `ayudante_archived/` (`limpiador.py`, `interpretar_arch_d.py`) y `compila_reporte_csv/` (`compila_sabana_v6.3.py`).
  - `informacion/` *(ignorada en Git)*: `CWH_TOTAL.csv` y los 9 `REPORT MONTH *.csv`.
- `documentacion/`: Ayuda oficial descompilada en `File_html/File/` (`Lava/`, `Macro/`, `Python/`).
- `.agents/rules/`: Reglas fijas del proyecto (`lava-vulcan.md`).
