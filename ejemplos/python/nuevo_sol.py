"""
==================================================
        nuevo_sol (ex gem_updater) - Control de Versiones
==================================================
v.1.3 (2026-12-26)
- Agregado argumento CLI '--modelo <NOMBRE>' (o '--modelo=<NOMBRE>') para
  sincronizar unicamente el/los bloques de rutas.txt que coincidan con el
  modelo seleccionado (usado desde visualizar_por_bloque.lava).

v.1.2 (2026-12-26)
- Renombrado a nuevo_sol.py y movido a scripts/.
- Log actualizado a nuevo_sol.log y rutas resueltas relativas a SCRIPT_DIR.

v.1.1 (2026-02-19)
- Modificación crítica: Sincronización estrictamente unidireccional (Servidor -> Local).
- El script NUNCA intentará reemplazar o modificar archivos en el servidor.
- Si el archivo local es más reciente que el del servidor, se ignora la acción.

v.1.0 (2025-08-20)
- Funcionalidad inicial con modos de operación:
  - --silencioso: reemplaza archivos sin confirmación.
  - --asesino: no crea backups, solo elimina el archivo obsoleto.
  - --ninja: reemplaza sin confirmación y sin backup.
- Lógica de comparación de fechas y nombres mejorada.
- Manejo robusto de errores y logging de acciones.
- Permite procesar múltiples directorios desde 'rutas.txt'.
==================================================
"""

import os
import re
import datetime
import shutil
import unicodedata
import logging
import sys
from dataclasses import dataclass
from datetime import datetime
from difflib import SequenceMatcher
from typing import Dict, List, Optional, Tuple
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent

# --- Configuración del logger ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(SCRIPT_DIR / "nuevo_sol.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# Mapeo de meses en español a números, con variaciones
MESES_BASE = {
    "enero": "01", "febrero": "02", "marzo": "03", "abril": "04",
    "mayo": "05", "junio": "06", "julio": "07", "agosto": "08",
    "septiembre": "09", "setiembre": "09", "octubre": "10",
    "noviembre": "11", "diciembre": "12",
    "ene": "01", "feb": "02", "mar": "03", "abr": "04", "may": "05",
    "jun": "06", "jul": "07", "ago": "08", "sept": "09", "set": "09",
    "oct": "10", "nov": "11", "dic": "12",
    "juliol": "07", "deciembre": "12", "diciembe": "12", "dicimebre": "12",
    "marxo": "03", "abrll": "04", "maio": "05", "juno": "06", "juino": "06",
    "agosot": "08", "octubr": "10", "octub": "10", "nobiembre": "11",
    "noviemre": "11",
}

# Patrones de fecha que intentaremos reconocer, en este orden
PATRON_DD_MES_YYYY = re.compile(r"(\d{1,2})([A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)(\d{4})")
PATRON_YYYYMMDD = re.compile(r"(20\d{2}|19\d{2})(\d{2})(\d{2})")
PATRON_DD_MES_YY = re.compile(r"(\d{1,2})([A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)(\d{2})")

@dataclass
class FileEntry:
    nombre: str
    fecha: datetime
    ruta: str
    path: str

# --- Utilidades ---
def strip_accents(s: str) -> str:
    nfkd = unicodedata.normalize("NFD", s)
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()

def mes_a_num(token_mes: str) -> Optional[str]:
    t = strip_accents(token_mes)
    if t in MESES_BASE:
        return MESES_BASE[t]
    
    mejor_mes, mejor_score = None, 0.0
    for k in MESES_BASE.keys():
        score = SequenceMatcher(None, t, k).ratio()
        if score > mejor_score:
            mejor_mes, mejor_score = k, score
    if mejor_mes and mejor_score >= 0.75:
        return MESES_BASE[mejor_mes]
    return None

def localizar_fecha_en_nombre(nombre: str) -> Optional[Tuple[datetime, Tuple[int, int]]]:
    s = nombre
    m = PATRON_DD_MES_YYYY.search(s)
    if m:
        dia, mes_tok, anio = m.groups()
        mm = mes_a_num(mes_tok)
        if mm:
            try:
                dt = datetime.strptime(f"{int(dia):02d}-{mm}-{anio}", "%d-%m-%Y")
                return dt, m.span()
            except ValueError:
                pass

    m = PATRON_YYYYMMDD.search(s)
    if m:
        anio, mes, dia = m.groups()
        try:
            dt = datetime.strptime(f"{anio}-{mes}-{dia}", "%Y-%m-%d")
            return dt, m.span()
        except ValueError:
            pass
    
    m = PATRON_DD_MES_YY.search(s)
    if m:
        dia, mes_tok, yy = m.groups()
        mm = mes_a_num(mes_tok)
        if mm:
            try:
                anio_full = 2000 + int(yy)
                dt = datetime.strptime(f"{int(dia):02d}-{mm}-{anio_full}", "%d-%m-%Y")
                return dt, m.span()
            except ValueError:
                pass

    return None

def base_de_nombre(nombre: str) -> Optional[Tuple[str, str]]:
    loc = localizar_fecha_en_nombre(nombre)
    if not loc:
        return None
    _, (i, _) = loc

    base = nombre[:i]
    base = base.rstrip("_- .")
    if not base:
        base = nombre

    bk = strip_accents(base)
    bk = re.sub(r"[\s\-]+", "_", bk)
    bk = re.sub(r"[^a-z0-9_\.]+", "", bk)
    return bk, base

def listar_archivos_en(ruta: str) -> List[str]:
    try:
        return [f for f in os.listdir(ruta) if os.path.isfile(os.path.join(ruta, f))]
    except Exception as e:
        logging.warning(f"No se pudo listar '{ruta}': {e}")
        return []

def agrupar_por_base(ruta: str) -> Dict[str, List[FileEntry]]:
    out: Dict[str, List[FileEntry]] = {}
    for nombre in listar_archivos_en(ruta):
        loc = localizar_fecha_en_nombre(nombre)
        bases = base_de_nombre(nombre)
        if not loc or not bases:
            continue
        fecha, _ = loc
        base_key, base_humano = bases
        path = os.path.join(ruta, nombre)
        entry = FileEntry(nombre, fecha, ruta, path)
        out.setdefault(base_key, []).append(entry)
    return out

def elegir_mas_reciente(entries: List[FileEntry]) -> FileEntry:
    return max(entries, key=lambda e: e.fecha)

def leer_rutas_desde_txt(archivo: Optional[str] = None) -> Optional[List[Tuple[str, str, str]]]:
    if archivo is None:
        archivo = str(SCRIPT_DIR / "rutas.txt")
    if not os.path.isfile(archivo):
        print(f"\nERROR: No se encontró el archivo '{archivo}'.")
        return None
    
    with open(archivo, "r", encoding="utf-8") as f:
        lines = [ln.strip() for ln in f.readlines()]
    
    bloques: List[Tuple[str, str, str]] = []
    buf: List[str] = []

    def flush_buf():
        nonlocal buf, bloques
        b = [x for x in buf if x]
        if len(b) >= 3:
            titulo, local, server = b[0], b[1], b[2]
            bloques.append((titulo, local, server))
        buf = []

    for ln in lines:
        if ln == "":
            flush_buf()
        else:
            buf.append(ln)
    flush_buf()
    return bloques

def preguntar_si_no(prompt: str) -> bool:
    try:
        resp = input(prompt).strip().lower()
    except (EOFError, KeyboardInterrupt):
        return False
    return resp in {"y", "yes", "s", "si", "sí"}

def reemplazar_archivo(obsoleto: FileEntry, nuevo: FileEntry, modo_asesino: bool = False) -> bool:
    try:
        if os.path.abspath(obsoleto.path) == os.path.abspath(nuevo.path):
            logging.warning("Los paths son iguales; no hay nada que hacer.")
            return False
        
        if os.path.exists(obsoleto.path):
            if not modo_asesino:
                backup_dir = Path(obsoleto.ruta) / "backup"
                if not backup_dir.exists():
                    backup_dir.mkdir(parents=True)
                shutil.move(obsoleto.path, str(backup_dir / obsoleto.nombre))
                logging.info(f"Archivo obsoleto LOCAL '{obsoleto.nombre}' movido a backup.")
            else:
                os.remove(obsoleto.path)
                logging.info(f"Archivo obsoleto LOCAL '{obsoleto.nombre}' eliminado (modo asesino).")
        else:
            logging.warning(f"Archivo obsoleto '{obsoleto.nombre}' no encontrado, no se puede hacer backup.")
        
        shutil.copy2(nuevo.path, obsoleto.ruta)
        logging.info(f"Archivo nuevo '{nuevo.nombre}' descargado a '{obsoleto.ruta}'.")
        return True
    except Exception as e:
        logging.error(f"Error en reemplazo: {e}")
        return False

# --- Proceso principal ---

def comparar_par(titulo: str, local_path: str, server_path: str, modo_silencioso: bool, modo_asesino: bool):
    if not os.path.isdir(local_path):
        logging.error(f"La ruta LOCAL no existe: {local_path}")
        return None
    if not os.path.isdir(server_path):
        logging.error(f"La ruta SERVER no existe: {server_path}")
        return None
    
    m_local = agrupar_por_base(local_path)
    m_server = agrupar_por_base(server_path)
    
    logging.info(f"Iniciando análisis para: {titulo}")
    logging.info(f"Archivos en local: {len(m_local)} | Archivos en servidor: {len(m_server)}")
    
    bases = set(m_local.keys()) | set(m_server.keys())
    
    reemplazados_count = 0
    errores_count = 0

    for base in sorted(bases):
        L = m_local.get(base, [])
        S = m_server.get(base, [])
        
        if not L and not S:
            continue
            
        latest_L = elegir_mas_reciente(L) if L else None
        latest_S = elegir_mas_reciente(S) if S else None
        
        # Si existe en local pero NO en server, no hacemos nada (protegemos el server).
        if latest_L and not latest_S:
            logging.info(f"[{base}] Archivo solo existe en LOCAL. Se omite para proteger el SERVIDOR.")
            continue
        
        # Si existe en server pero NO en local, lo descargamos.
        if latest_S and not latest_L:
            logging.info(f"Nuevo en SERVER: {latest_S.nombre} [{latest_S.fecha.date()}]")
            if modo_silencioso or preguntar_si_no("¿Descargar al LOCAL? (y/n): "):
                try:
                    shutil.copy2(latest_S.path, local_path)
                    logging.info("Descarga realizada con éxito.")
                    reemplazados_count += 1
                except Exception as e:
                    logging.error(f"Error al copiar: {e}")
                    errores_count += 1
            continue
            
        # Si existe en ambos lados, comparamos fechas (Unidireccional Server -> Local)
        if latest_L and latest_S:
            if latest_S.fecha > latest_L.fecha:
                # El servidor tiene una versión más nueva.
                obsoleto, nuevo = latest_L, latest_S
                
                logging.info(f"Obsoleto en LOCAL: {obsoleto.nombre} [{obsoleto.fecha.date()}]")
                logging.info(f"Actualización en SERVER: {nuevo.nombre} [{nuevo.fecha.date()}]")
                
                if modo_silencioso or preguntar_si_no("¿Actualizar archivo local con la versión del servidor? (y/n): "):
                    if reemplazar_archivo(obsoleto, nuevo, modo_asesino):
                        reemplazados_count += 1
                    else:
                        errores_count += 1
                else:
                    logging.info("Actualización omitida por el usuario.")
            else:
                # Si latest_L.fecha >= latest_S.fecha
                logging.info(f"[{base}] El archivo LOCAL está actualizado o es más reciente. No se hace nada.")

    return reemplazados_count, errores_count

def normalizar_filtro_modelo(texto: str) -> str:
    t = strip_accents(texto or "")
    t = re.sub(r"\.tri$", "", t)
    t = re.sub(r"^cavidades[\s_\-]+", "", t)
    t = re.sub(r"^(?:el|la|las|los)[\s_\-]+", "", t)
    t = re.sub(r"[\s_\-]+", "", t)
    return t


def extraer_filtro_modelo(argv: List[str]) -> Optional[str]:
    for idx, arg in enumerate(argv):
        low = arg.lower()
        if low.startswith("--modelo="):
            return arg.split("=", 1)[1].strip()
        if low == "--modelo" and idx + 1 < len(argv):
            return argv[idx + 1].strip()
    return None


def main():
    """Función principal que orquesta el proceso."""
    # Detecta los modos de operación desde los argumentos de la línea de comandos
    raw_args = sys.argv[1:]
    args = [arg.lower() for arg in raw_args]
    modo_silencioso = "--silencioso" in args or "--ninja" in args
    modo_asesino = "--asesino" in args or "--ninja" in args
    filtro_modelo = extraer_filtro_modelo(raw_args)

    logging.info("--- Iniciando nuevo_sol v.1.3 (Solo Descarga) ---")
    if modo_silencioso:
        logging.info("Modo silencioso activado: Se actualizarán los archivos automáticamente.")
    if modo_asesino:
        logging.info("Modo asesino activado: Los archivos locales obsoletos serán eliminados sin backup.")
    if filtro_modelo:
        logging.info(f"Filtro de modelo activo: {filtro_modelo}")

    bloques = leer_rutas_desde_txt()
    if not bloques:
        return

    if filtro_modelo:
        clave_filtro = normalizar_filtro_modelo(filtro_modelo)
        bloques_filtrados = []
        for titulo, local, server in bloques:
            c_tit = normalizar_filtro_modelo(titulo)
            c_loc = normalizar_filtro_modelo(os.path.basename(local.rstrip("\\/")))
            c_srv = normalizar_filtro_modelo(os.path.basename(server.rstrip("\\/")))
            if (clave_filtro in c_tit or c_tit in clave_filtro or
                clave_filtro in c_loc or c_loc in clave_filtro or
                clave_filtro in c_srv or c_srv in clave_filtro):
                bloques_filtrados.append((titulo, local, server))
        if not bloques_filtrados:
            logging.warning(f"Ningun bloque en rutas.txt coincide con el modelo '{filtro_modelo}'.")
            return
        bloques = bloques_filtrados

    total_reemplazados = 0
    total_errores = 0

    for titulo, local, server in bloques:
        logging.info("=" * 50)
        logging.info(f"Análisis para: {titulo.upper()}")
        logging.info("=" * 50)
        resultado_par = comparar_par(titulo, local, server, modo_silencioso, modo_asesino)
        
        if resultado_par:
            reemplazados, errores = resultado_par
            total_reemplazados += reemplazados
            total_errores += errores
        else:
            total_errores += 1
    
    logging.info("=" * 50)
    logging.info("Resumen Final de la Ejecución")
    logging.info("=" * 50)
    logging.info(f"Archivos descargados/actualizados: {total_reemplazados}")
    logging.info(f"Errores encontrados: {total_errores}")
    logging.info("=" * 50)
    logging.info("--- nuevo_sol finalizado ---")

if __name__ == "__main__":
    main()