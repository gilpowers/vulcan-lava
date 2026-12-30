# ==============================================================================
# Nombre:      pintar_copias_conc.py
# Version:     1.0 (SuperSeba 2027 - v2.2-estable)
# Objetivo:    Helper opcional invocado por conciliar_planes.lava para pintar
#              las COPIAS locales (.00t) segun leyenda_colores.csv usando
#              maptek.vulcan.triangulation.set_colour(idx).
#              Nunca altera los solidos originales; solo actua dentro de la
#              carpeta de copias indicada por argumento.
# Uso:         python pintar_copias_conc.py <carpeta_copias> <leyenda_colores.csv>
# ==============================================================================

import csv
import os
import sys


def main():
    if len(sys.argv) < 3:
        return 2

    carpeta = os.path.abspath(sys.argv[1])
    leyenda = os.path.abspath(sys.argv[2])
    if not os.path.isdir(carpeta) or not os.path.isfile(leyenda):
        return 2

    try:
        from maptek import vulcan
    except Exception:
        # En Vulcan 11 sin SDK Python instalado, salimos con codigo != 0
        # para que conciliar_planes.lava informe el fallback limpiamente.
        return 3

    pintados = 0
    with open(leyenda, "r", encoding="utf-8") as fh:
        hdr = fh.readline()
        delim = ";" if hdr.count(";") > hdr.count(",") else ","
        fh.seek(0)
        reader = csv.DictReader(fh, delimiter=delim)
        for row in reader:
            nombre = (row.get("Archivo_Copia") or "").strip()
            idx_raw = (row.get("Color_Idx") or "").strip()
            if not nombre or not idx_raw:
                continue
            ruta = os.path.join(carpeta, nombre)
            if not os.path.isfile(ruta):
                continue
            try:
                color_idx = int(idx_raw)
            except ValueError:
                continue
            try:
                with vulcan.triangulation(ruta, "w") as tri:
                    tri.set_colour(color_idx)
                pintados += 1
            except Exception:
                try:
                    tri = vulcan.triangulation(ruta, "w")
                    tri.set_colour(color_idx)
                    tri.save()
                    pintados += 1
                except Exception:
                    continue

    return 0 if pintados > 0 else 4


if __name__ == "__main__":
    sys.exit(main())
