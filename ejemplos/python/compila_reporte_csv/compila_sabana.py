# ==============================================================================
# OBJETIVO DEL SCRIPT:
# Generar una "Súper Sábana" (Master Wide Table) donde la información se expande
# horizontalmente. Cada fila representa una única actividad, y las variables 
# (Quantity, OZ_AU, etc.) se agrupan en bloques de 12 meses hacia la derecha.
# El script interactúa con el usuario para sincronizar cronológicamente los 
# meses, descartando información de años futuros y rellenando vacíos con ceros.
#
# LÓGICA DE PROCESAMIENTO:
# 1. Pide al usuario el número de mes calendario que corresponde al "REPORT MONTH 1".
# 2. Lee cada archivo, segmenta las variables y elimina subtotales (filas/columnas).
# 3. Transforma los datos a formato largo para alinear todas las minas y atributos.
# 4. Calcula el Mes Calendario real (Mes_Reporte + Mes_Inicio - 1). 
# 5. Descarta cualquier registro que supere el mes 12 (salto de año).
# 6. Agrupa (Pivot) los datos extendiendo las columnas bajo el formato 'Variable_MM'.
# 7. Garantiza que existan los 12 meses exactos para cada variable, ordenando la 
#    sábana y exportando el resultado final.
#
# CONTROL DE CAMBIOS:
# ------------------------------------------------------------------------------
# Versión | Fecha       | Autor   | Descripción del Cambio
# ------------------------------------------------------------------------------
#  6.0    | 19/05/2026  | Gemini  | Nueva topología: Fusión en Súper Sábana horizontal
#         |             |         | (12 meses x N Variables) sincronizada al calendario.
# ==============================================================================

import os
import io
import re
import pandas as pd
import glob

# ==============================================================================
# CONFIGURACIÓN: Variables a procesar (Se expandirán a _01, _02... _12)
# ==============================================================================
VARIABLES_A_PROCESAR = ["Quantity", "OZ_AU", "OZ_AG", "TON_ZN"]
# ==============================================================================

def solicitar_mes_inicio():
    while True:
        try:
            mes = int(input("\n>>> ¿A qué mes calendario (1 al 12) corresponde el REPORT MONTH 1?: "))
            if 1 <= mes <= 12:
                return mes
            else:
                print("Por favor, ingresa un número válido entre 1 y 12.")
        except ValueError:
            print("Entrada inválida. Escribe un número entero (ej: 1, 5, 11).")

def procesar_archivo_sábana(ruta_archivo):
    nombre_archivo = os.path.basename(ruta_archivo)
    nombre_mina = nombre_archivo.replace("REPORT MONTH ", "").replace(".csv", "")
    
    dict_secciones = {}
    current_section = None
    current_lines = []
    
    # 1. Lectura e identificación de secciones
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
    
    # 2. Conversión y pre-limpieza
    for var_name, csv_text in dict_secciones.items():
        df_sec = pd.read_csv(io.StringIO(csv_text))
        
        # Limpieza de Totales
        df_sec = df_sec.dropna(subset=['Activity Name'])
        df_sec = df_sec.drop(columns=['TOTAL'], errors='ignore')
        
        df_sec.insert(0, 'Variable', var_name)
        df_sec.insert(0, 'Mina', nombre_mina)
        
        columnas_meses = [col for col in df_sec.columns if 'REPORT MONTH' in col]
        columnas_meta = [col for col in df_sec.columns if col not in columnas_meses and col != 'Variable']
        
        # Convertir a formato largo para calcular el calendario
        df_long = df_sec.melt(
            id_vars=columnas_meta + ['Variable'], 
            value_vars=columnas_meses, 
            var_name='Columna_RM', 
            value_name='Valor'
        )
        
        # Extraer el número del mes del texto "REPORT MONTH X"
        df_long['RM_Num'] = df_long['Columna_RM'].apply(lambda x: int(re.search(r'\d+', str(x)).group()) if re.search(r'\d+', str(x)) else 0)
        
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
        df_mina_long = procesar_archivo_sábana(archivo)
        if not df_mina_long.empty:
            todos_los_datos.append(df_mina_long)
    except Exception as e:
        print(f"Error procesando {archivo}: {e}")

if todos_los_datos:
    print("\nProcesando Súper Sábana y sincronizando calendario...")
    df_master_long = pd.concat(todos_los_datos, ignore_index=True)
    
    # 3. Matemática de Meses: Calcular el mes calendario real
    df_master_long['Mes_Calendario'] = df_master_long['RM_Num'] + mes_inicio - 1
    
    # 4. Descartar los meses que se pasen al año siguiente (> 12)
    df_master_long = df_master_long[df_master_long['Mes_Calendario'] <= 12].copy()
    
    # 5. Crear el nombre definitivo de la columna (Ej: "Quantity_01", "OZ_AU_11")
    df_master_long['Pivot_Col'] = df_master_long.apply(lambda row: f"{row['Variable']}_{row['Mes_Calendario']:02d}", axis=1)
    
    # Definir qué columnas son puramente informativas (Atributos de mina y actividad)
    columnas_excluir = ['Variable', 'Columna_RM', 'RM_Num', 'Mes_Calendario', 'Pivot_Col', 'Valor']
    columnas_metadata = [c for c in df_master_long.columns if c not in columnas_excluir]
    
    # Rellenar vacíos en atributos para que Pandas no elimine filas al agrupar
    df_master_long[columnas_metadata] = df_master_long[columnas_metadata].fillna("N/A")
    
    # 6. PIVOT: Empujar todo hacia la derecha
    df_wide = df_master_long.pivot_table(
        index=columnas_metadata, 
        columns='Pivot_Col', 
        values='Valor', 
        aggfunc='sum'
    ).reset_index()
    
    # 7. Garantizar y ordenar las columnas (12 meses por cada variable configurada)
    orden_final = columnas_metadata.copy()
    for var in VARIABLES_A_PROCESAR:
        for m in range(1, 13):
            col_name = f"{var}_{m:02d}"
            # Si el mes no existía en ningún archivo, se crea la columna vacía
            if col_name not in df_wide.columns:
                df_wide[col_name] = 0.0
            orden_final.append(col_name)
            
    df_wide = df_wide[orden_final]
    
    # Rellenar cualquier espacio en blanco provocado por cruces inexistentes con ceros
    df_wide = df_wide.fillna(0.0)
    
    # Revertir los "N/A" técnicos a campos vacíos originales para limpieza visual
    df_wide[columnas_metadata] = df_wide[columnas_metadata].replace("N/A", "")

    # Exportar resultados
    output_csv = "SuperSabana_Maestra.csv"
    # output_excel = "SuperSabana_Maestra.xlsx"
    
    df_wide.to_csv(output_csv, index=False)
    # df_wide.to_excel(output_excel, index=False)
    
    print(f"\n¡Éxito Total! Súper sábana generada ({len(df_wide)} filas y {len(df_wide.columns)} columnas).")
#    print(f"Archivos guardados: '{output_csv}' y '{output_excel}'")
    print(f"Archivo guardado: '{output_csv}'")
else:
    print("No se encontraron datos válidos para procesar.")
