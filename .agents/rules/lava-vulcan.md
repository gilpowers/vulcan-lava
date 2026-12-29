# Reglas del Proyecto `vulcan-lava`

1. **Idioma y contexto:** Responder siempre en español, de forma concisa y técnica. Al iniciar trabajo en este proyecto, consultar `CONTEXTO_PROYECTO.md` para conocer el estado actual y las decisiones tomadas.
2. **Tecnología principal y versión oficial:** La versión oficial en el entorno laboral es **Maptek Vulcan 11** (mantener compatibilidad con Vulcan 12). Priorizar **Lava (Perl embebido de Maptek Vulcan)** y **GPAN** para todos los scripts operativos dentro de Vulcan (por compatibilidad entre versiones sin depender del SDK de Python). Usar Python estándar (`Tkinter`) solo para utilidades externas como `launcher_gui.py` si aplica.
3. **Documentación oficial de referencia:** Antes de usar clases o métodos de Lava, verificar las firmas reales en `documentacion/File_html/File/Lava/` (`LAVA_CLASSES.HTM`, `LAVA_FUNCTIONS.HTM`, `GPAN.htm`, `File/Macro/`). Nunca inventar clases o métodos no documentados.
4. **Convenciones de código Lava:**
   - Usar `use strict; use warnings; use utf8; use Lava;` (y `use Macro;` cuando se use `RunMenu` / `PanelResults`).
   - Todo script nuevo o modificado debe llevar el **header estándar** (`Nombre`, `Version`, `Objetivo`, `Autor/Fecha`, `Changelog`).
   - Buscar nombres de templates (`LP`) y atributos (`Bloque`, `Veta`) de forma **case-insensitive** (`lc`/`uc`). Valores como `MIL_W` y `C&F` son bloques válidos.
   - Cuidar el parámetro de ancho en `$panel->item($label, \$var, $width)` y mantener los textos de `pick_list_data` dentro de ese ancho o comparar por prefijo (`/^1\./`) para evitar truncamiento silencioso.
   - `Lava::Panel` solo tiene botones `OK` / `Cancel`; usar `logical_button` (checkboxes) o `pick_list_data` para opciones.
   - Leer rutas configurables desde `%CONFIG` con soporte de archivo externo `config_rutas.txt` (`CLAVE=VALOR`).
5. **Geología y Sondajes:** No filtrar sondajes por coordenadas de collares (`vulcan::isisdb`); usar el filtro espacial `"Extents"` de `GEOL_DRILL_LOAD` sobre la traza 3D.
6. **Estructura del proyecto:**
   - `scripts/`: `ayudante.lava`, `actualizar_superseba.bat` y `ayudante.data/` (módulos `.lava`, `pintar_copias_conc.py`, `ayudante_paneles.gpan`, `calendario_eventos.csv`). Los inventarios CSV, `reportes_bloques/`, `planes/` y `conciliaciones/` se generan en ejecución local y no se versionan.
   - `ejemplos/`: scripts de referencia vigentes (`megajoint.lava`, `macro_basicos/cortes_y_mas.lava`, `python/ayudante_archived/`, `python/compila_reporte_csv/`).
   - `documentacion/File_html/`: ayuda oficial de `File.chm` descompilada.
