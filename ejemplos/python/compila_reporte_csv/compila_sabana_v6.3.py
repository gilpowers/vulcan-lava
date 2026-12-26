# ==============================================================================
# OBJETIVO DEL SCRIPT:
# Generar una "Súper Sábana" (Master Wide Table) extendiendo variables en 
# bloques de 12 meses hacia la derecha.
# Identifica minas desde un array predefinido (tolerando variaciones ortográficas), 
# flexibiliza la lectura de los meses usando expresiones regulares y permite 
# concatenar multiples archivos de una misma mina.
#
# LÓGICA DE PROCESAMIENTO:
# 1. Pide al usuario el número de mes calendario de inicio.
# 2. Agrupa los archivos CSV del directorio según el nombre de la mina.
# 3. Detecta columnas de meses usando regex (columnas que terminan en números).
# 4. Transforma los datos a formato largo.
# 5. Auditoría de Conflictos: Evalúa superposiciones de datos o atributos para  
#    una misma mina. Si detecta error, detiene la ejecución, alerta al usuario 
#    y EXCLUYE todos los archivos de esa mina al continuar.
# 6. Calcula el Mes Calendario real y descarta cualquier registro > 12.
# 7. Agrupa y garantiza 12 columnas (01 al 12) exactas para cada variable.
# 8. Exporta el resultado en un único archivo CSV con timestamp.
#
# CONTROL DE CAMBIOS:
# ------------------------------------------------------------------------------
# Versión | Fecha       | Autor   | Descripción del Cambio
# ------------------------------------------------------------------------------
#  6.0    | 19/05/2026  | Gemini  | Topología horizontal 12 meses x N Variables.
#  6.1    | 23/06/2026  | Gemini  | Inclusión array de minas, regex para meses 
#         |             |         | y output CSV con timestamp. Límite intacto.
#  6.2    | 23/06/2026  | Gemini  | Normalización de strings para tolerar variantes.
#  6.3    | 03/09/2026  | Gemini  | Integración de agrupación multi-archivo por mina 
#         |             |         | y auditoría estricta de conflictos con pausa 
#         |             |         | interactiva y exclusión total de fuente.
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
            mes = int(input("\n>>> Indique a que mes calendario (1 al 12) corresponde el primer mes: "))
            if 1 <= mes <= 12:
                return mes
            else:
                print("Error: Ingresa un numero valido entre 1 y 12.")
        except ValueError:
            print("Entrada invalida. Escribe un numero entero.")

def obtener_nombre_mina(ruta_archivo):
    nombre_base = os.path.basename(ruta_archivo)
    nombre_simplificado = re.sub(r'[\s\-_]', '', nombre_base).lower()
    
    for mina in MINAS_CONOCIDAS:
        mina_simplificada = re.sub(r'[\s\-_]', '', mina).lower()
        if mina_simplificada in nombre_simplificado:
            return mina
            
    return nombre_base.replace(".csv", "").replace("REPORT MONTH ", "").strip()

def procesar_archivo_sabana(ruta_archivo, nombre_mina):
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
        
        # Deteccion flexible de meses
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
        
        df_long['RM_Num'] = df_long['Columna_RM'].apply(
            lambda x: int(re.search(r'\d+$', str(x).strip()).group()) if re.search(r'\d+$', str(x).strip()) else 0
        )
        
        df_long['Valor'] = pd.to_numeric(df_long['Valor'], errors='coerce').fillna(0)
        lista_dfs_largos.append(df_long)
        
    if not lista_dfs_largos:
        return pd.DataFrame()
        
    return pd.concat(lista_dfs_largos, ignore_index=True)

def auditar_conflictos_mina(df_mina, nombre_mina):
    """
    Evalua el bloque de datos de una mina buscando duplicidades matematicas o 
    inconsistencias en los metadatos. Retorna True si detecta conflictos.
    """
    columnas_tecnicas = ['Mina', 'Variable', 'Columna_RM', 'RM_Num', 'Valor']
    columnas_meta = [c for c in df_mina.columns if c not in columnas_tecnicas]
    
    # 1. Auditoria de Metadatos
    df_meta = df_mina[['Activity Name'] + columnas_meta].fillna("VACIO")
    conflictos_meta = df_meta.groupby('Activity Name').nunique() > 1
    has_meta_conflict = conflictos_meta.any().any()
    
    # 2. Auditoria de Datos Superpuestos
    dupes = df_mina.duplicated(subset=['Activity Name', 'Variable', 'RM_Num'], keep=False)
    has_data_conflict = dupes.any()
    
    if has_meta_conflict or has_data_conflict:
        print("\n" + "="*80)
        print(f"[!] ALERTA CRITICA DE CONFLICTO DETECTADA EN LA MINA: {nombre_mina.upper()}")
        print("="*80)
        if has_data_conflict:
            print("- Existen datos superpuestos (valores duplicados en misma variable y mes).")
        if has_meta_conflict:
            print("- Existe inconsistencia de atributos (misma actividad con metadatos diferentes).")
        print("\nACCION REQUERIDA: Favor revisar y corregir los archivos fuente.")
        input(">>> Presiona ENTER para EXCLUIR toda esta mina y continuar la compilacion...")
        return True
        
    return False

# --- INICIO DEL PROCESO ---
mes_inicio = solicitar_mes_inicio()
print("\nIdentificando archivos y agrupando por mina...")

archivos_csv = glob.glob("*.csv")
archivos_por_mina = {}

# Agrupacion inteligente de archivos
for archivo in archivos_csv:
    if "SuperSabana" in archivo or "consolidado_" in archivo or "Master_" in archivo:
        continue
    
    mina = obtener_nombre_mina(archivo)
    if mina not in archivos_por_mina:
        archivos_por_mina[mina] = []
    archivos_por_mina[mina].append(archivo)

todos_los_datos = []

for mina, lista_archivos in archivos_por_mina.items():
    dfs_mina = []
    for archivo in lista_archivos:
        print(f"Extrayendo datos de: {archivo} (Asignado a: {mina})")
        try:
            df_archivo = procesar_archivo_sabana(archivo, mina)
            if not df_archivo.empty:
                dfs_mina.append(df_archivo)
        except Exception as e:
            print(f"Error procesando {archivo}: {e}")
            
    if dfs_mina:
        df_mina_consolidado = pd.concat(dfs_mina, ignore_index=True)
        
        # Auditoria de conflictos antes de autorizar el ingreso a la sabana
        conflicto = auditar_conflictos_mina(df_mina_consolidado, mina)
        if conflicto:
            print(f"[!] Mina '{mina}' excluida de la compilacion.\n")
            continue
            
        todos_los_datos.append(df_mina_consolidado)

if todos_los_datos:
    print("\nProcesando Super Sabana y sincronizando calendario...")
    df_master_long = pd.concat(todos_los_datos, ignore_index=True)
    
    df_master_long['Mes_Calendario'] = df_master_long['RM_Num'] + mes_inicio - 1
    
    # Descartar registros que superen el mes 12 (limite anual)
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

    # Exportacion en CSV con Timestamp
    timestamp_corto = datetime.now().strftime("%y%m%d_%H%M")
    output_csv = f"SuperSabana_Maestra_{timestamp_corto}.csv"
    
    df_wide.to_csv(output_csv, index=False)
    
    print(f"\nProceso completado con exito.")
    print(f"Archivo exportado: '{output_csv}' ({len(df_wide)} filas x {len(df_wide.columns)} columnas).")
else:
    print("\nNo se compilaron datos (no se encontraron archivos o todos fueron excluidos).")
