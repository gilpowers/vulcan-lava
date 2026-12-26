import os

def seleccionar_archivo():
    archivos = [f for f in os.listdir() if f.endswith('.arch_d')]
    if not archivos:
        print("No se encontraron archivos con extensión .arch_d en el directorio actual.")
        return None
    
    print("Archivos disponibles para analizar:")
    for i, archivo in enumerate(archivos, start=1):
        print(f"{i}. {archivo}")
    
    while True:
        try:
            eleccion = int(input("Ingrese el número del archivo a analizar: "))
            if 1 <= eleccion <= len(archivos):
                return archivos[eleccion - 1]
            else:
                print(f"Por favor ingrese un número entre 1 y {len(archivos)}.")
        except ValueError:
            print("Entrada inválida. Por favor ingrese un número.")

def interpretar_arch_d(nombre_archivo):
    elementos = {}
    resumen_detalle = []

    try:
        with open(nombre_archivo, 'r', encoding='utf-8', errors='ignore') as f:
            bloque_actual = []
            tipo_actual = None
            nombre_actual = None

            for linea in f:
                linea = linea.strip()
                # Buscamos el final de un bloque "End: nombre"
                if linea.startswith("End:"):
                    # Procesar bloque previo si existe
                    if tipo_actual is not None and nombre_actual is not None:
                        if tipo_actual not in elementos:
                            elementos[tipo_actual] = {
                                "cantidad": 0,
                                "nombres": [],
                                "parametros": []
                            }
                        elementos[tipo_actual]["cantidad"] += 1
                        if len(elementos[tipo_actual]["nombres"]) < 5:
                            elementos[tipo_actual]["nombres"].append(nombre_actual)
                            # Tomar primeros 5 líneas de parámetros (si hay)
                            parametros = [l for l in bloque_actual if l and not l.startswith("End:")][:5]
                            elementos[tipo_actual]["parametros"].append(parametros)
                        # Guardar bloque completo para detalle
                        resumen_detalle.append({
                            "tipo": tipo_actual,
                            "nombre": nombre_actual,
                            "contenido": bloque_actual.copy()
                        })

                    bloque_actual = []
                    tipo_actual = None
                    nombre_actual = None
                else:
                    bloque_actual.append(linea)
                    # Extraer tipo y nombre del header del bloque (ej: "POLHED: LINE_21")
                    if tipo_actual is None and ":" in linea:
                        partes = linea.split(":", 1)
                        tipo_actual = partes[0].strip()
                        nombre_actual = partes[1].strip()

        # Mostrar resumen en consola
        print("\nResumen de elementos encontrados:")
        print(f"{'Tipo de elemento':20} {'Cantidad':8} {'Ejemplos de nombres'}")
        print("-"*60)
        for tipo, datos in elementos.items():
            ejemplos = ", ".join(datos["nombres"])
            print(f"{tipo:20} {datos['cantidad']:8} {ejemplos}")

        # Mostrar parámetros clave ejemplo
        print("\nEjemplo de parámetros para cada tipo (máx 5 por tipo):")
        for tipo, datos in elementos.items():
            print(f"\n>>> Tipo: {tipo}")
            for i, params in enumerate(datos["parametros"]):
                print(f"Elemento '{datos['nombres'][i]}' parámetros:")
                for p in params:
                    print(f"  {p}")
                if i == 4:
                    break

        # Guardar reporte extenso a archivo
        reporte_txt = nombre_archivo + "_reporte.txt"
        with open(reporte_txt, 'w', encoding='utf-8') as rep:
            rep.write("Reporte extenso de análisis del archivo arch_d\n\n")
            for item in resumen_detalle:
                rep.write(f"Tipo: {item['tipo']}  Nombre: {item['nombre']}\n")
                rep.write("Contenido:\n")
                for l in item['contenido']:
                    rep.write(f"{l}\n")
                rep.write("\n" + "-"*40 + "\n\n")

        print(f"\nReporte extenso guardado en: {reporte_txt}")

    except Exception:
        print("Ocurrió un error inesperado durante la lectura o análisis del archivo.")

if __name__ == "__main__":
    archivo = seleccionar_archivo()
    if archivo:
        print(f"\nAnalizando archivo: {archivo}\n")
        interpretar_arch_d(archivo)
    else:
        print("No se seleccionó ningún archivo para analizar.")
