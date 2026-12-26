import os
import re
from pathlib import Path
from datetime import datetime

# Versión 1.1 -Última actualización: 2025-10-29
# Funcionalidad: Eliminación de elementos duplicados en archivos .arch_d
# Criterios estrictos de igualdad:
#  - T3DHED: mismos campos 'Origin' y 'Text' idénticos
#  - POLHED: igual número de puntos y coincidencia exacta de coordenadas (orden estricto)
# No considera otros atributos para esta comparación.

EXTENSION_OBJETIVO = ".arch_d"
RUTA_OFICIAL_BASE = Path.cwd()  # Directorio base para archivos

def extraer_coordenadas_polhed(bloque):
    """
    Obtiene lista de puntos (x, y, z) desde las líneas que comienzan con 'Point:'
    :param bloque: str, bloque de texto completo correspondiente a un POLHED
    :return: lista de tuples (x, y, z) con coordenadas en orden
    """
    coords = []
    for linea in bloque.splitlines():
        if linea.strip().startswith("Point:"):
            partes = linea.split()
            if len(partes) >= 5:
                try:
                    x = float(partes[2])
                    y = float(partes[3])
                    z = float(partes[4])
                    coords.append((x, y, z))
                except ValueError:
                    pass  # Ignorar líneas con formato incorrecto
    return coords

def extraer_origin_y_text_t3dhed(bloque):
    """
    Extrae los campos Origin (tupla xyz) y Text (str concatenado) de bloque T3DHED.
    Solo estos campos serán usados para determinar igualdad entre T3DHED.
    :param bloque: str, bloque completo de un T3DHED
    :return: origin (tuple), text (str)
    """
    origin = None
    text_lines = []
    captura_texto = False
    for linea in bloque.splitlines():
        if linea.startswith("Origin:"):
            # Extrae coordenadas Origin
            partes = linea.split()
            try:
                origin = (float(partes[2]), float(partes[3]), float(partes[4]))
            except (IndexError, ValueError):
                origin = None
        elif linea.startswith("Text:"):
            captura_texto = True
            # Línea después de "Text:" puede contener texto parcialmente
            text_lines.append(linea[5:].strip())
        elif captura_texto:
            # Captura todas las líneas siguientes hasta final bloque
            if linea.strip() == "":
                captura_texto = False
            else:
                text_lines.append(linea.strip())
    text = "\n".join(text_lines).strip()
    return origin, text

def bloques_iguales_polhed(b1, b2):
    """
    Compara dos bloques POLHED para igualdad estricta según número y orden de puntos y sus coordenadas exactas.
    :param b1, b2: bloques POLHED en texto
    :return: True si iguales, False si distintos
    """
    coords1 = extraer_coordenadas_polhed(b1)
    coords2 = extraer_coordenadas_polhed(b2)
    if len(coords1) != len(coords2):
        return False
    for p1, p2 in zip(coords1, coords2):
        if p1 != p2:
            return False
    return True

def bloques_iguales_t3dhed(b1, b2):
    """
    Compara dos bloques T3DHED estrictamente por igualdad en campos Origin y Text.
    :param b1, b2: bloques T3DHED en texto
    :return: True si iguales, False si distintos
    """
    origin1, text1 = extraer_origin_y_text_t3dhed(b1)
    origin2, text2 = extraer_origin_y_text_t3dhed(b2)
    return (origin1 == origin2) and (text1 == text2)

def interpretar_archivo(archivo_path):
    """
    Lee archivo .arch_d completo, identifica bloques POLHED y T3DHED,
    devuelve lista de todos los bloques y sus tipos.
    :param archivo_path: Path o str con ruta al archivo
    :return: lista de tuples (tipo, bloque_texto)
    """
    texto_completo = Path(archivo_path).read_text(encoding='utf-8', errors='ignore')
    patron_bloques = re.compile(r'(^\w+:.*?)(?=^\w+:|$)', re.DOTALL | re.MULTILINE)
    bloques = []
    for grupo in patron_bloques.finditer(texto_completo):
        bloque = grupo.group(1)
        tipo_match = re.match(r'^(\w+):', bloque)
        if tipo_match:
            tipo = tipo_match.group(1)
            bloques.append((tipo, bloque))
    return bloques

def limpiar_archivo(input_path):
    """
    Limpia archivo .arch_d eliminando bloques POLHED y T3DHED duplicados según criterios estrictos.
    Genera archivo limpio y reporte con lista de eliminaciones.
    :param input_path: ruta archivo a limpiar
    """
    print(f"Iniciando limpieza estricta del archivo: {input_path}")
    bloques = interpretar_archivo(input_path)
    nuevos_bloques = []
    eliminados_indices = set()

    # Listas para rastrear bloques únicos
    polhed_unicos = []
    t3dhed_unicos = []

    # Recorremos bloques por índice para conservar orden
    for idx, (tipo, bloque) in enumerate(bloques):
        if tipo == "POLHED":
            duplicado = False
            for unico in polhed_unicos:
                if bloques_iguales_polhed(bloque, unico):
                    duplicado = True
                    break
            if not duplicado:
                polhed_unicos.append(bloque)
                nuevos_bloques.append(bloque)
            else:
                eliminados_indices.add(idx)
        elif tipo == "T3DHED":
            duplicado = False
            for unico in t3dhed_unicos:
                if bloques_iguales_t3dhed(bloque, unico):
                    duplicado = True
                    break
            if not duplicado:
                t3dhed_unicos.append(bloque)
                nuevos_bloques.append(bloque)
            else:
                eliminados_indices.add(idx)
        else:
            # Cualquier otro tipo lo mantiene sin evaluar duplicados
            nuevos_bloques.append(bloque)

    # Generar contenido nuevo concatenando bloques únicos y otros
    contenido_limpio = "\n\n".join(nuevos_bloques)

    # Guardar archivo limpio
    path_limpio = Path(input_path).with_name(Path(input_path).stem + "-overkill" + Path(input_path).suffix)
    path_limpio.write_text(contenido_limpio, encoding='utf-8')
    print(f"Archivo limpio guardado en: {path_limpio}")

    # Guardar log de eliminados
    path_log = Path(input_path).with_name(Path(input_path).stem + "-overkill-log.txt")
    with open(path_log, 'w', encoding='utf-8') as f_log:
        f_log.write("Bloques eliminados (índices en archivo original):\n")
        for index in sorted(eliminados_indices):
            f_log.write(f"{index}\n")
    print(f"Reporte de eliminaciones guardado en: {path_log}")

    # Resumen en consola
    print(f"Total bloques originales: {len(bloques)}")
    print(f"Duplicados POLHED eliminados: {len(polhed_unicos) - (len(bloques) - len(eliminados_indices))}")
    print(f"Duplicados T3DHED eliminados: {len(t3dhed_unicos) - (len(bloques) - len(eliminados_indices))}")
    print(f"Total bloques eliminados: {len(eliminados_indices)}")

if __name__ == "__main__":
    # Selector simple de archivos para limpieza - ajustable según necesidad
    archivos = [f for f in os.listdir() if f.endswith(EXTENSION_OBJETIVO)]
    if not archivos:
        print("No se encontraron archivos .arch_d en el directorio actual.")
    else:
        print("Archivos disponibles para limpiar:")
        for i, archivo in enumerate(archivos, start=1):
            print(f"{i}. {archivo}")
        seleccion = input("Ingrese número de archivo a limpiar: ")
        try:
            seleccionado = archivos[int(seleccion) - 1]
            limpiar_archivo(seleccionado)
        except (IndexError, ValueError):
            print("Selección no válida. Terminando ejecución.")
