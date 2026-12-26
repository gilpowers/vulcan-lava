# ==============================================================================
# OBJETIVO DEL SCRIPT:
# Generar una "Súper Sábana" (Master Wide Table) donde la información se expande
# horizontalmente. Cada fila representa una única actividad, y las variables 
# (Quantity, OZ_AU, etc.) se agrupan en bloques de 12 meses hacia la derecha.
# Esta versión identifica minas desde un array predefinido (con tolerancia a 
# variaciones de nombres compuestos) y flexibiliza la lectura de los meses 
# usando expresiones regulares.
#
# LÓGICA DE PROCESAMIENTO:
# 1. Pide al usuario el número de mes calendario que corresponde al primer mes.
# 2. Identifica la mina comparando el nombre del archivo con un array de nombres,
#    ignorando espacios, guiones y guiones bajos para atrapar cualquier variante.
# 3. Detecta columnas de meses usando regex (columnas que terminan en números).
# 4. Transforma los datos a formato largo y calcula el Mes Calendario real.
# 5. Descarta estrictamente cualquier registro que supere el mes 12.
# 6. Agrupa y garantiza 12 meses exactos para cada variable.
# 7. Exporta el resultado en un único archivo CSV con timestamp.
#
# CONTROL DE CAMBIOS:
# ------------------------------------------------------------------------------
# Versión | Fecha       | Autor   | Descripción del Cambio
# ------------------------------------------------------------------------------
#  6.0    | 19/05/2026  | Gemini  | Topología horizontal 12 meses x N Variables.
#  6.1    | 23/06/2026  | Gemini  | Inclusión array nombres de minas, detección 
#         |             |         | de meses por expresión regular y output 
#         |             |         | único en CSV con timestamp. Límite anual intacto.
#  6.2    | 23/06/2026  | Gemini  | Normalización de strings (Regex) para tolerar 
#         |             |         | variantes en nombres compuestos de minas 
#         |             |         | (ej. "alhue core", "alhue-core", "Alhue_Core").
# ==============================================================================

import os
import io
import re
import pandas as pd
import glob
from datetime import datetime

# ==============================================================================
# CONFIGURACIÓN GENERAL
# ==============================================================================
VARIABLES_A_PROCESAR = ["Quantity", "OZ_AU", "OZ_AG", "TON_ZN"]

MINAS_CONOCIDAS = [
    "Maqui", "Peumo", "Pataguas", "Fantasma", "Mina_Este", "Alhue_Core", 
    "Marisol", "Tribuna", "PVSur", "Los_Patos", "El_Roble", "Oportunidad"
]
# ==============================================================================

def solicitar_mes_inicio():
    while True:
        try:
            mes = int(input("\n>>> ¿A qué mes calendario corresponde el primer mes de los archivos?: "))
            if 1 <= mes <= 12:
                return mes
            else:
                print("Por favor, ingresa un número válido entre 1 y 12.")
        except ValueError:
            print("Entrada inválida. Escribe un número entero (ej: 1, 5, 11).")

def obtener_nombre_mina(ruta_archivo):
    nombre_base = os.path.basename(ruta_archivo)
    # Normalizar el nombre del archivo: quita espacios, guiones y guiones bajos
    nombre_simplificado = re.sub(r'[\s\-_]', '', nombre_base).lower()
    
    for mina in MINAS_CONOCIDAS:
        # Normalizar el nombre del array con la misma regla
        mina_simplificada = re.sub(r'[\s\-_]', '', mina).lower()
        
        if mina_simplificada in nombre_simplificado:
            return mina
    
    # Respaldo si no hay coincidencia
    return nombre_base.replace(".csv", "").replace("REPORT MONTH ", "").strip()

def procesar_archivo_sabana(ruta_archivo):
    nombre_mina = obtener_nombre_mina(ruta_archivo)
    
    dict_secciones = {}
    current_section = None
    current_lines = []
    
    with open(ruta_archivo, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            line_stripped = line.strip()
            if not line_stripped:
                continue
            
            primer_elemento = line_stripped.split(',')[0].strip()
            if primer_elemento in VARIABLES_A_PROCESAR:
                if current_section and current_lines:
                    dict_secciones[current_section] = "".join(current_lines)
                current_section = primer_elemento
                current_lines = []
            else:
                if current_section is not None:
                    current_lines.append(line)
                    
        if current_section and current_lines:
            dict_secciones[current_section] = "".join(current_lines)
            
    lista_dfs_largos = []
    
    for var_name, csv_text in dict_secciones.items():
        df_sec = pd.read_csv(io.StringIO(csv_text))
        
        # Limpieza de Totales
        df_sec = df_sec.dropna(subset=['Activity Name'])
        df_sec = df_sec.drop(columns=['TOTAL'], errors='ignore')
        
        df_sec.insert(0, 'Variable', var_name)
        df_sec.insert(0, 'Mina', nombre_mina)
        
        # Detección flexible de meses usando expresión regular (termina en número)
        columnas_meses = []
        for col in df_sec.columns:
            if re.search(r'\d+$', str(col).strip()):
                columnas_meses.append(col)
                
        columnas_meta = [col for col in df_sec.columns if col not in columnas_meses and col != 'Variable']
        
        df_long = df_sec.melt(
            id_vars=columnas_meta + ['Variable'], 
            value_vars=columnas_meses, 
            var_name='Columna_RM', 
            value_name='Valor'
        )
        
        # Extracción del número de mes desde el nombre de la columna
        df_long['RM_Num'] = df_long['Columna_RM'].apply(
            lambda x: int(re.search(r'\d+$', str(x).strip()).group()) if re.search(r'\d+$', str(x).strip()) else 0
        )
        
        df_long['Valor'] = pd.to_numeric(df_long['Valor'], errors='coerce').fillna(0)
        lista_dfs_largos.append(df_long)
        
    if not lista_dfs_largos:
        return pd.DataFrame()
        
    return pd.concat(lista_dfs_largos, ignore_index=True)

# --- INICIO DEL PROCESO ---
mes_inicio = solicitar_mes_inicio()
print("\nIniciando compilación de archivos...")

archivos_csv = glob.glob("*.csv")
todos_los_datos = []

for archivo in archivos_csv:
    if "SuperSabana" in archivo or "consolidado_" in archivo or "Master_" in archivo:
        continue
        
    print(f"Extrayendo datos de: {archivo}...")
    try:
        df_mina_long = procesar_archivo_sabana(archivo)
        if not df_mina_long.empty:
            todos_los_datos.append(df_mina_long)
    except Exception as e:
        print(f"Error procesando {archivo}: {e}")

if todos_los_datos:
    print("\nProcesando Súper Sábana y sincronizando calendario...")
    df_master_long = pd.concat(todos_los_datos, ignore_index=True)
    
    df_master_long['Mes_Calendario'] = df_master_long['RM_Num'] + mes_inicio - 1
    
    # Descartar registros que superen el mes 12 (límite anual)
    df_master_long = df_master_long[df_master_long['Mes_Calendario'] <= 12].copy()
    
    df_master_long['Pivot_Col'] = df_master_long.apply(lambda row: f"{row['Variable']}_{row['Mes_Calendario']:02d}", axis=1)
    
    columnas_excluir = ['Variable', 'Columna_RM', 'RM_Num', 'Mes_Calendario', 'Pivot_Col', 'Valor']
    columnas_metadata = [c for c in df_master_long.columns if c not in columnas_excluir]
    
    df_master_long[columnas_metadata] = df_master_long[columnas_metadata].fillna("N/A")
    
    df_wide = df_master_long.pivot_table(
        index=columnas_metadata, 
        columns='Pivot_Col', 
        values='Valor', 
        aggfunc='sum'
    ).reset_index()
    
    # Garantizar exactamente las 12 columnas por variable
    orden_final = columnas_metadata.copy()
    for var in VARIABLES_A_PROCESAR:
        for m in range(1, 13):
            col_name = f"{var}_{m:02d}"
            if col_name not in df_wide.columns:
                df_wide[col_name] = 0.0
            orden_final.append(col_name)
            
    df_wide = df_wide[orden_final]
    df_wide = df_wide.fillna(0.0)
    df_wide[columnas_metadata] = df_wide[columnas_metadata].replace("N/A", "")

    # Exportación en CSV con Timestamp
    timestamp_corto = datetime.now().strftime("%y%m%d_%H%M")
    output_csv = f"SuperSabana_Maestra_{timestamp_corto}.csv"
    
    df_wide.to_csv(output_csv, index=False)
    
    print(f"\nProceso completado con éxito.")
    print(f"Archivo exportado: '{output_csv}' ({len(df_wide)} filas x {len(df_wide.columns)} columnas).")
else:
    print("No se encontraron datos válidos para procesar.")
