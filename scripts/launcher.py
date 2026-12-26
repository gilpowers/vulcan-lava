import os
import sys

def mostrar_scripts_y_ejecutar():
    """
    Muestra una lista de scripts Python en la carpeta actual y ejecuta
    la elección del usuario.
    """
    scripts = [f for f in os.listdir('.') if f.endswith('.py') and f != 'launcher.py']
    
    if not scripts:
        print("ERROR: No se encontraron archivos Python (.py) en la carpeta actual.")
        sys.exit(1)
        
    print("=========================================")
    print("Scripts Python disponibles:")
    print("=========================================")
    for i, script in enumerate(scripts, 1):
        print(f"[{i}] {script}")
    
    print(f"[0] Salir")
    
    while True:
        try:
            eleccion = int(input("\nIngrese el número del script que desea ejecutar: "))
            
            if eleccion == 0:
                print("Saliendo del lanzador.")
                sys.exit(0)
            elif 1 <= eleccion <= len(scripts):
                script_elegido = scripts[eleccion - 1]
                print("\n=========================================")
                print(f"Ejecutando: {script_elegido}")
                print("=========================================")
                os.system(f"python {script_elegido}")
                break
            else:
                print("Número no válido. Inténtelo de nuevo.")
        except ValueError:
            print("Entrada inválida. Ingrese un número.")
        except KeyboardInterrupt:
            print("\nProceso cancelado.")
            sys.exit(0)

if __name__ == "__main__":
    mostrar_scripts_y_ejecutar()
