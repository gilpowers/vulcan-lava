# Proyecto `vulcan-lava` — **`SuperSeba 2027`** (`v2.7-estable`)

Suite modular en **Lava (Perl de Maptek Vulcan) + GPAN** para planificación minera (LP / MP / CP), visualización integrada por `Modelo`/`Bloque` (o `-- TODOS --`), control de cambios (`Descargar` y `Publicar` solo en planes **`TRIM`** con `backup/` + `log_cambios.csv`), gestión dinámica **`PLAN (n)`** y conciliación de adherencia `BENCH`. Todos los CSV generados usan separador **`,`** (RFC-4180) y los lectores toleran `,` y `;`.

> Para retomar el contexto completo, convenciones técnicas, paleta Vulcan (`alh.scd`) y hoja de ruta en **Antigravity Web**, ver [CONTEXTO_PROYECTO.md](CONTEXTO_PROYECTO.md).

## Flujo de trabajo (Antigravity Web + Vulcan local)
1. Editar y versionar el código en **GitHub / Antigravity Web** (`main`, tags `v1.0-estable`, ..., `v2.5-estable`, `v2.6-estable`, `v2.7-estable`).
2. En el PC con **Maptek Vulcan 11** *(versión oficial en entorno laboral; compatible también con Vulcan 12)*, sin necesidad de instalar Git ni tokens:
   - **Actualización directa (`scripts\actualizar_superseba.bat`):** descarga `main` desde GitHub vía PowerShell, actualiza scripts y `calendario_eventos.txt` (limpiando obsoletos) **sin tocar** `config_rutas.txt`, `calendario_personal.txt`, logs ni `planes\`, compila `ayudante_paneles.gpan` → `.cgp` con `pc.exe` y se **auto-actualiza**.
   - **Compilar solo GPAN local (`scripts\compilar_gpan.bat`):** compila `ayudante.data\*.gpan` → `*.cgp` con `pc.exe` **sin descargar nada de la red**, ideal cuando editas textos/botones manualmente en el `.gpan`.

## Estructura del repositorio
- **`scripts/`** (raíz del producto limpio):
  - `ayudante.lava` (`v5.7`, **`SuperSeba 2027 - v2.7-estable`**): Orquestador con efeméride de hoy + **3 próximos eventos en 3 `editbox` `readonly`** (`txt_efem_1..3`), calendarios TXT (`H`/`R`/`P`), tildes UTF-8, bloques `Configuración → Visualización → Creación`.
  - `actualizar_superseba.bat`: Actualizador 1-clic desde GitHub + limpieza + compilador GPAN + auto-actualización.
  - `compilar_gpan.bat`: Compilador local de `*.gpan` → `*.cgp` sin red.
  - **`ayudante.data/`**: Módulos `.lava`, helper `.py`, GPAN y calendarios:
    - `ayudante_paneles.gpan` (`v2.8`) + `calendario_eventos.txt`.
    - `configurador_rutas.lava` (`v4.5`): `cfg_bienvenida`, `cfg_plan_edit` en 3 bloques, Lista de Planes simplificada, `<PLAN>_cwh_bd.csv`.
    - `descargar.lava` (`v1.9`): **`Descargar`** restringido a planes **`TRIM`**, layers estandarizadas `<PLAN>_<MODELO>` (`FMT_4`), sync `utime` y últimos 10 logs.
    - `publicar.lava` (`v3.0`): **`Publicar`** restringido a planes **`TRIM`**, chequeo de conflicto, diff `POLHED`, backup `_vN`, sync `utime` y `log_cambios.csv` (`,`).
    - `conciliar_planes.lava` (`v1.4`) + `pintar_copias_conc.py` (`v1.0`): `(Solidos BENCH)`, comparativas por **`Mes_Ini`** (`Peak_Prod` solo informativo), pivote de bloque con `Modelo`/`Bloque`/`Nombre_Amistoso`, botón **`Abrir carpeta`**, CSV con `,` (RFC-4180).
    - `generar_inventario.lava` (`v4.3`): `<PLAN>_cwh_bd.csv`, inventarios CSV con `,` (RFC-4180), `RESUMEN_<PLAN>`.
    - `visualizar_por_bloque.lava` (`v4.3`): selector **`PLAN (n)`** con `-- TODOS --` en `Modelo` (2/3) y `Bloque` (3/3).
    - `actualizar_cavidades.lava` (`v1.4`), `topos_2027_r5.lava` (`v5.3`), `geologia_generico.lava` (`v2.0`), `importar_csv_generico.lava` (`v1.7`).
- **`ejemplos/`**, **`documentacion/`**, **`.agents/rules/`**.
