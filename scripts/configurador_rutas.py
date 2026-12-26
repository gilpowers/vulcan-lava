# ==============================================================================
# Nombre:      configurador_rutas.py
# Version:     1.5
# Objetivo:    Interfaz grafica Tkinter para administrar scripts/config_rutas.txt
#              organizado en 4 grupos (Topografias, Plan, Geologia, Otros) en
#              paneles de Red y Local (sin presets), mas vinculos mklink /J.
# Autor/Fecha: 2026-12-26
# Changelog:
#   - [2026-12-26] v1.0: Primera version con 2 pestanas (Rutas config_rutas.txt
#                  y Vinculos Cortos mklink /J), presets y verificador.
#   - [2026-12-26] v1.1: PRESET_SIMULADA alineado con scripts/red_simulada/.
#   - [2026-12-26] v1.2: Eliminados todos los presets.
#   - [2026-12-26] v1.3: Paneles separados: 1) Red -> 2) Local -> 3) Vinculos.
#   - [2026-12-26] v1.4: Unificados SUBIDOR_DESTINO_DIR y LOG_CAMBIOS_CSV en
#                  EJES_ARCHD_DIR; SOLIDOS_DIR -> "Solidos Plan (.00t):".
#   - [2026-12-26] v1.5: Items agrupados en 4 bloques (Topografias, Plan,
#                  Geologia, Otros) y agregada CAVIDADES_LOCAL.
# ==============================================================================

import os
import subprocess
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(SCRIPT_DIR, "config_rutas.txt")

# (titulo_grupo, [(clave, etiqueta, tipo: 'dir' | 'file'), ...])
GRUPOS_RED = [
    ("1) Topografias", [
        ("TOPOS_RED",     "Topografias DWG (Red):",    "dir"),
        ("CAVIDADES_DIR", "Cavidades .00t (Red):",     "dir"),
        ("CSV_TARUGOS",   "CSV Tarugos (Red):",        "file"),
    ]),
    ("2) Plan", [
        ("EJES_ARCHD_DIR", "Ejes .arch_d y log (Red):", "dir"),
        ("SOLIDOS_DIR",    "Solidos Plan (.00t):",      "dir"),
    ]),
    ("3) Geologia", [
        ("SONDAJES_RED",  "Sondajes .isis (Red):",     "dir"),
        ("CANALETAS_RED", "Canaletas .isis (Red):",    "dir"),
    ]),
    ("4) Otros", [
        ("CSV_Q_BARTON",  "CSV Q_Barton (Red):",       "file"),
    ]),
]

GRUPOS_LOCALES = [
    ("1) Topografias", [
        ("CAVIDADES_LOCAL", "Cavidades .00t (Local):", "dir"),
    ]),
    ("2) Plan", [
        ("SUBIDOR_ORIGEN_DIR", "Subidor - Export local:", "dir"),
    ]),
    ("3) Geologia", [
        ("SONDAJES_LOCAL",  "Sondajes .isis (Local):",  "dir"),
        ("CANALETAS_LOCAL", "Canaletas .isis (Local):", "dir"),
    ]),
]

TODAS_CLAVES = [
    item
    for _, items in (GRUPOS_RED + GRUPOS_LOCALES)
    for item in items
]


def leer_config_existente():
    """Lee config_rutas.txt si existe; sin presets, parte con campos vacios."""
    valores = {clave: "" for clave, _, _ in TODAS_CLAVES}
    if os.path.isfile(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as fh:
            for linea in fh:
                linea = linea.strip()
                if not linea or linea.startswith("#") or "=" not in linea:
                    continue
                clave, val = linea.split("=", 1)
                clave = clave.strip()
                val = val.strip()
                if clave in valores:
                    valores[clave] = val
    return valores


def es_junction(ruta):
    """Devuelve True si la ruta es un punto de analisis (Junction/Symlink) en Windows."""
    if not os.path.exists(ruta):
        return False
    try:
        attrs = os.lstat(ruta).st_file_attributes
        return bool(attrs & 0x0400)  # FILE_ATTRIBUTE_REPARSE_POINT
    except AttributeError:
        return os.path.islink(ruta)


class ConfiguradorApp(tk.Tk):
    """Aplicacion principal del configurador de rutas y vinculos cortos."""

    def __init__(self):
        super().__init__()
        self.title("Configurador de Rutas - vulcan-lava")
        self.geometry("920x630")
        self.minsize(780, 540)

        self.vars = {}
        self.lbl_estado = {}

        hdr = ttk.Frame(self, padding=(12, 10, 12, 0))
        hdr.pack(fill=tk.X)
        ttk.Label(
            hdr,
            text=f"Archivo de configuracion: {CONFIG_PATH}",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.tab_red = ttk.Frame(self.notebook, padding=12)
        self.tab_local = ttk.Frame(self.notebook, padding=12)
        self.tab_links = ttk.Frame(self.notebook, padding=12)

        self.notebook.add(self.tab_red, text="1. Carpetas de Red")
        self.notebook.add(self.tab_local, text="2. Carpetas Locales")
        self.notebook.add(self.tab_links, text="3. Vinculos Cortos (mklink /J)")

        self._construir_tab_red(self.tab_red)
        self._construir_tab_local(self.tab_local)
        self._construir_tab_vinculos(self.tab_links)
        self._cargar_valores(leer_config_existente())

    def _construir_grupos(self, parent, grupos):
        for titulo_grupo, lista_claves in grupos:
            grupo = ttk.LabelFrame(parent, text=titulo_grupo, padding=(10, 6))
            grupo.pack(fill=tk.X, expand=False, pady=(0, 8))
            grupo.columnconfigure(1, weight=1)

            for idx, (clave, etiqueta, tipo) in enumerate(lista_claves):
                ttk.Label(grupo, text=etiqueta, width=28).grid(
                    row=idx, column=0, sticky="w", pady=3, padx=(0, 6)
                )
                var = tk.StringVar()
                var.trace_add("write", lambda *_a, c=clave: self._actualizar_estado(c))
                self.vars[clave] = var

                entry = ttk.Entry(grupo, textvariable=var)
                entry.grid(row=idx, column=1, sticky="ew", pady=3)

                btn = ttk.Button(
                    grupo,
                    text="...",
                    width=4,
                    command=lambda c=clave, t=tipo: self._examinar(c, t),
                )
                btn.grid(row=idx, column=2, padx=(6, 6), pady=3)

                lbl = tk.Label(grupo, text="", width=10, anchor="w", font=("Segoe UI", 8, "bold"))
                lbl.grid(row=idx, column=3, sticky="w", pady=3)
                self.lbl_estado[clave] = lbl

    def _construir_tab_red(self, parent):
        ttk.Label(
            parent,
            text="Paso 1: Selecciona las carpetas y archivos de origen en la red (o red simulada).",
            foreground="#444444",
        ).pack(anchor="w", pady=(0, 8))

        self._construir_grupos(parent, GRUPOS_RED)

        btns = ttk.Frame(parent)
        btns.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(
            btns,
            text="Verificar rutas",
            command=self._verificar_todas,
        ).pack(side=tk.LEFT)

        ttk.Button(
            btns,
            text="Siguiente: Carpetas Locales ->",
            command=lambda: self.notebook.select(self.tab_local),
        ).pack(side=tk.RIGHT)

    def _construir_tab_local(self, parent):
        ttk.Label(
            parent,
            text="Paso 2: Selecciona las carpetas locales de trabajo en este computador y guarda.",
            foreground="#444444",
        ).pack(anchor="w", pady=(0, 8))

        self._construir_grupos(parent, GRUPOS_LOCALES)

        btns = ttk.Frame(parent)
        btns.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(
            btns,
            text="<- Volver a Red",
            command=lambda: self.notebook.select(self.tab_red),
        ).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Button(
            btns,
            text="Verificar rutas",
            command=self._verificar_todas,
        ).pack(side=tk.LEFT)

        ttk.Button(
            btns,
            text="Guardar config_rutas.txt",
            command=self._guardar_config,
        ).pack(side=tk.RIGHT)

    def _construir_tab_vinculos(self, parent):
        ttk.Label(
            parent,
            text=(
                "Crea un vinculo corto (Junction via cmd /c mklink /J) para apuntar rutas\n"
                "largas de OneDrive o carpetas locales hacia una ruta corta compatible con Vulcan.\n"
                "No requiere permisos de Administrador."
            ),
            justify="left",
        ).pack(anchor="w", pady=(0, 12))

        grid = ttk.Frame(parent)
        grid.pack(fill=tk.X)
        grid.columnconfigure(1, weight=1)

        self.var_destino_real = tk.StringVar()
        self.var_ruta_corta = tk.StringVar(value=r"C:\VulcanLinks\proyecto")

        ttk.Label(grid, text="Carpeta destino real (OneDrive):", width=30).grid(
            row=0, column=0, sticky="w", pady=6
        )
        ttk.Entry(grid, textvariable=self.var_destino_real).grid(
            row=0, column=1, sticky="ew", pady=6
        )
        ttk.Button(
            grid,
            text="Examinar...",
            command=self._examinar_destino_vinculo,
        ).grid(row=0, column=2, padx=(6, 0), pady=6)

        ttk.Label(grid, text="Ruta corta del vinculo (Junction):", width=30).grid(
            row=1, column=0, sticky="w", pady=6
        )
        ttk.Entry(grid, textvariable=self.var_ruta_corta).grid(
            row=1, column=1, sticky="ew", pady=6
        )

        btns = ttk.Frame(parent)
        btns.pack(fill=tk.X, pady=(14, 8))

        ttk.Button(
            btns,
            text="Crear Vinculo Corto (mklink /J)",
            command=self._crear_vinculo,
        ).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Button(
            btns,
            text="Eliminar Vinculo",
            command=self._eliminar_vinculo,
        ).pack(side=tk.LEFT)

        self.lbl_vinculo_estado = ttk.Label(parent, text="", foreground="#333333")
        self.lbl_vinculo_estado.pack(anchor="w", pady=(8, 0))

    def _cargar_valores(self, diccionario):
        for clave, _, _ in TODAS_CLAVES:
            if clave in diccionario:
                self.vars[clave].set(diccionario[clave])
        self._verificar_todas()

    def _actualizar_estado(self, clave):
        ruta = self.vars[clave].get().strip()
        if not ruta:
            self.lbl_estado[clave].config(text="Vacio", fg="gray")
            return
        if os.path.exists(ruta):
            self.lbl_estado[clave].config(text="OK", fg="green")
        else:
            self.lbl_estado[clave].config(text="No existe", fg="red")

    def _verificar_todas(self):
        for clave, _, _ in TODAS_CLAVES:
            self._actualizar_estado(clave)

    def _examinar(self, clave, tipo):
        actual = self.vars[clave].get().strip()
        inicial = actual if os.path.isdir(actual) else (
            os.path.dirname(actual) if os.path.isdir(os.path.dirname(actual)) else SCRIPT_DIR
        )
        if tipo == "file":
            sel = filedialog.askopenfilename(
                initialdir=inicial,
                title=f"Seleccionar archivo para {clave}",
                filetypes=[("Archivos CSV", "*.csv"), ("Todos", "*.*")],
            )
        else:
            sel = filedialog.askdirectory(
                initialdir=inicial,
                title=f"Seleccionar carpeta para {clave}",
            )
        if sel:
            self.vars[clave].set(os.path.normpath(sel))

    def _guardar_config(self):
        lineas = [
            "# ==============================================================================",
            "# config_rutas.txt - Generado por configurador_rutas.py",
            "# Formato: CLAVE=VALOR (leido automaticamente por los scripts .lava)",
            "# ==============================================================================",
            "",
            "# --- Rutas de Red ---",
        ]
        for titulo_grupo, items in GRUPOS_RED:
            lineas.append(f"# {titulo_grupo}")
            for clave, _, _ in items:
                val = self.vars[clave].get().strip()
                if val:
                    lineas.append(f"{clave}={val}")

        lineas.extend(["", "# --- Rutas Locales ---"])
        for titulo_grupo, items in GRUPOS_LOCALES:
            lineas.append(f"# {titulo_grupo}")
            for clave, _, _ in items:
                val = self.vars[clave].get().strip()
                if val:
                    lineas.append(f"{clave}={val}")

        with open(CONFIG_PATH, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lineas) + "\n")

        self._verificar_todas()
        messagebox.showinfo("Guardado", f"Configuracion guardada en:\n{CONFIG_PATH}")

    def _examinar_destino_vinculo(self):
        sel = filedialog.askdirectory(title="Seleccionar carpeta destino real")
        if sel:
            self.var_destino_real.set(os.path.normpath(sel))

    def _crear_vinculo(self):
        destino = self.var_destino_real.get().strip()
        vinculo = self.var_ruta_corta.get().strip()

        if not destino or not vinculo:
            messagebox.showerror("Error", "Debe indicar la carpeta destino real y la ruta corta.")
            return
        if not os.path.isdir(destino):
            messagebox.showerror("Error", f"La carpeta destino no existe:\n{destino}")
            return
        if os.path.exists(vinculo):
            messagebox.showerror("Error", f"Ya existe un archivo o carpeta en:\n{vinculo}")
            return

        padre = os.path.dirname(vinculo)
        if padre and not os.path.isdir(padre):
            os.makedirs(padre, exist_ok=True)

        res = subprocess.run(
            ["cmd", "/c", "mklink", "/J", vinculo, destino],
            capture_output=True,
            text=True,
        )
        if res.returncode == 0:
            self.lbl_vinculo_estado.config(text=f"Vinculo creado: {vinculo} -> {destino}")
            messagebox.showinfo("Exito", f"Vinculo corto creado:\n{vinculo}\n-> {destino}")
        else:
            err = (res.stderr or res.stdout or "").strip()
            messagebox.showerror("Error al crear vinculo", err or "No se pudo ejecutar mklink /J.")

    def _eliminar_vinculo(self):
        vinculo = self.var_ruta_corta.get().strip()
        if not vinculo or not os.path.exists(vinculo):
            messagebox.showwarning("Aviso", "La ruta del vinculo no existe.")
            return
        if not es_junction(vinculo):
            messagebox.showerror(
                "Seguridad",
                "La ruta indicada es una carpeta real (no un Junction).\n"
                "Por seguridad no se eliminara desde aqui.",
            )
            return

        res = subprocess.run(["cmd", "/c", "rmdir", vinculo], capture_output=True, text=True)
        if res.returncode == 0:
            self.lbl_vinculo_estado.config(text=f"Vinculo eliminado: {vinculo}")
            messagebox.showinfo("Listo", f"Vinculo eliminado:\n{vinculo}")
        else:
            err = (res.stderr or res.stdout or "").strip()
            messagebox.showerror("Error", err or "No se pudo eliminar el vinculo.")


if __name__ == "__main__":
    app = ConfiguradorApp()
    app.mainloop()
