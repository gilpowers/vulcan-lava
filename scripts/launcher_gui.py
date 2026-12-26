# ==============================================================================
# Nombre:      launcher_gui.py
# Version:     2.1
# Objetivo:    Interfaz grafica Tkinter para explorar una carpeta y ejecutar
#              scripts Python (.py) en su propio directorio de trabajo.
# Autor/Fecha: 2026-12-26 (Estandarizado desde launcher_gui_v2.py)
# Changelog:
#   - v2.0: Selector de carpeta con filedialog.askdirectory().
#   - [2026-12-26] v2.1: Estandarizado y movido a scripts/; se excluye a si
#                  mismo de la lista, pasa cwd=carpeta a subprocess.run y
#                  refresca el estado antes de ejecutar.
# ==============================================================================

import os
import sys
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

SCRIPT_ACTUAL = os.path.basename(__file__)


def obtener_scripts(carpeta):
    """Lista scripts .py en la carpeta dada, excluyendo launchers."""
    excluidos = {"launcher.py", "launcher_gui.py", "launcher_gui_v2.py", SCRIPT_ACTUAL}
    return sorted(
        f for f in os.listdir(carpeta)
        if f.endswith(".py") and f not in excluidos
    )


def actualizar_lista_scripts():
    carpeta = carpeta_path.get()
    if not os.path.isdir(carpeta):
        messagebox.showerror("Error", "La ruta especificada no es una carpeta valida.")
        return
    scripts = obtener_scripts(carpeta)
    combo_scripts["values"] = scripts
    if scripts:
        combo_scripts.current(0)
    else:
        combo_scripts.set("")
    lbl_status.config(text=f"{len(scripts)} scripts encontrados en:\n{carpeta}", fg="green")


def explorar_carpeta():
    carpeta = filedialog.askdirectory()
    if carpeta:
        carpeta_path.set(carpeta)
        actualizar_lista_scripts()


def ejecutar_script():
    carpeta = carpeta_path.get()
    script = combo_scripts.get()
    if not script:
        lbl_status.config(text="Por favor seleccione un script.", fg="red")
        return

    ruta_script = os.path.join(carpeta, script)
    lbl_status.config(text=f"Ejecutando {script}...", fg="blue")
    root.update_idletasks()

    try:
        subprocess.run([sys.executable, ruta_script], cwd=carpeta, check=True)
        lbl_status.config(text=f"Script {script} finalizado correctamente.", fg="green")
    except subprocess.CalledProcessError as e:
        lbl_status.config(text=f"Error al ejecutar {script}.", fg="red")
        messagebox.showerror("Error", f"El script termino con error:\n{e}")


def cerrar():
    root.destroy()


# ==============================================================================
# INTERFAZ PRINCIPAL
# ==============================================================================
root = tk.Tk()
root.title("Launcher de Scripts Python v2.1")
root.geometry("500x240")
root.resizable(False, False)

carpeta_path = tk.StringVar(value=os.path.dirname(os.path.abspath(__file__)))

frame_top = tk.Frame(root)
frame_top.pack(pady=10, padx=10, fill="x")

tk.Label(frame_top, text="Carpeta:").pack(side="left")
entry_path = tk.Entry(frame_top, textvariable=carpeta_path, width=48)
entry_path.pack(side="left", padx=(5, 5))
btn_browse = tk.Button(frame_top, text="Explorar...", command=explorar_carpeta)
btn_browse.pack(side="left")

tk.Label(root, text="Seleccione un script Python disponible:").pack(pady=(10, 5))

combo_scripts = ttk.Combobox(root, state="readonly", width=60)
combo_scripts.pack(pady=(0, 10))

btn_ejecutar = tk.Button(root, text="Ejecutar", command=ejecutar_script, width=20)
btn_ejecutar.pack(pady=5)

lbl_status = tk.Label(root, text="", fg="green", wraplength=460, justify="center")
lbl_status.pack(pady=5)

btn_salir = tk.Button(root, text="Salir", command=cerrar, width=20)
btn_salir.pack(pady=10)

actualizar_lista_scripts()
root.mainloop()
