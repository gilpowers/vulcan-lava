# Proyecto `vulcan-lava` (`ayudante.lava`)

Espacio de trabajo para centralizar documentación oficial de **Maptek Vulcan (Lava)**, scripts de referencia y herramientas productivas en **Lava (Perl de Vulcan)**.

> Para retomar el contexto completo del proyecto, ver [CONTEXTO_PROYECTO.md](CONTEXTO_PROYECTO.md).

## Estructura de carpetas

- `scripts/`: Scripts productivos estandarizados y archivos de inventario:
  - `ayudante.lava` (`v1.0`): Menú principal orquestador.
  - `visualizar_por_bloque.lava` (`v2.1`): Visualizador integral por `Modelo` y `Bloque` basado en inventario.
  - `generar_inventario.lava` (`v1.4`): Generador de `inventario_solidos.csv`, `inventario_cavidades.csv`, `inventario_objetos.csv` e `inventario_bloques.csv`.
  - `topos_2027_r5.lava` (`v5.0`): Importador de topografías `.dwg` por checkboxes + limpieza delta de `.00t`.
  - `geologia_generico.lava` (`v1.0`): Actualizador desde red y cargador de Canaletas y Sondajes (`.isis`).
  - `importar_csv_generico.lava` (`v1.1`): Importador de puntos CSV (`TARUGOS`, `Q_BARTON`, etc.) con ComboBox.
  - `subidor.lava` (`v1.0`): Subida de `.arch_d` con respaldo versionado, diff de `POLHED` y `log_cambios.csv`.
  - `launcher_gui.py` (`v2.1`): Launcher Tkinter para scripts Python externos.
- `ejemplos/`: Scripts de referencia y datos de prueba:
  - `macro_basicos/`: Bloques básicos grabados en Vulcan (`borrar_solidos.lava`, `cargar_layers.lava`, `cargar_tris.lava`, `imp_tribuna.lava`, `juntador.lava`, `separador.lava`, `prueba print consola.lava`).
  - `geologia/`, `importar_csv/`, `python/`, `elementos/` (`6-Ejes/` y `Solidos_Oficiales_Budget_2027.tri/`).
- `documentacion/`: Archivos `.chm` de Vulcan y ayuda descompilada en `File_html/` (`File/Lava/`, `File/Macro/`, `File/Python/`).
- `.agents/rules/`: Reglas fijas del proyecto (`lava-vulcan.md`).
