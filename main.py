"""
main.py — Aplicación de Escritorio: Gestión de Pacientes – Clínica SaludTotal
Tecnologías: Python 3 · Tkinter · mysql.connector
"""

import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys

# ─── Importar módulo de base de datos ───────────────────────────────────────
try:
    import database as db
except ImportError:
    print("ERROR: No se encontró database.py")
    sys.exit(1)

# ────────────────────────────────────────────────────────────────────────────
# Paleta de colores y estilos
# ────────────────────────────────────────────────────────────────────────────
COLORS = {
    "bg_dark":        "#0D1117",
    "bg_card":        "#161B22",
    "bg_input":       "#1C2430",
    "bg_sidebar":     "#0A0F16",
    "accent":         "#2EA043",
    "accent_hover":   "#3FB950",
    "accent_danger":  "#F85149",
    "accent_warning": "#D29922",
    "accent_info":    "#388BFD",
    "accent_purple":  "#8B5CF6",
    "text_primary":   "#F0F6FC",
    "text_secondary": "#8B949E",
    "text_muted":     "#484F58",
    "border":         "#30363D",
    "row_odd":        "#161B22",
    "row_even":       "#1C2430",
    "row_select":     "#1F3A5C",
    "header_bg":      "#21262D",
}

FONTS = {
    "title":   ("Segoe UI", 22, "bold"),
    "heading": ("Segoe UI", 14, "bold"),
    "subhead": ("Segoe UI", 11, "bold"),
    "body":    ("Segoe UI", 10),
    "small":   ("Segoe UI", 9),
    "mono":    ("Consolas", 10),
    "icon":    ("Segoe UI Emoji", 16),
}


# ────────────────────────────────────────────────────────────────────────────
# Ventana auxiliar: formulario de Paciente
# ────────────────────────────────────────────────────────────────────────────
class VentanaPaciente(tk.Toplevel):
    def __init__(self, parent, callback, paciente=None):
        super().__init__(parent)
        self.callback = callback
        self.paciente = paciente
        self.title("Editar Paciente" if paciente else "Nuevo Paciente")
        self.configure(bg=COLORS["bg_dark"])
        self.resizable(False, False)
        self.grab_set()

        self._build()

        # Centrar ventana
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")

    def _build(self):
        # ── Encabezado
        hdr = tk.Frame(self, bg=COLORS["bg_card"], padx=24, pady=18)
        hdr.pack(fill="x")
        icon = "✏️" if self.paciente else "➕"
        tk.Label(
            hdr, text=f"{icon}  {'Editar' if self.paciente else 'Nuevo'} Paciente",
            font=FONTS["heading"], bg=COLORS["bg_card"], fg=COLORS["text_primary"]
        ).pack(anchor="w")

        # ── Formulario
        form = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=20)
        form.pack(fill="both", expand=True)

        fields = [
            ("Nombre completo *", "nombre"),
            ("Edad", "edad"),
            ("Género", "genero"),
            ("Historial Médico", "historial"),
            ("Contacto (email/teléfono)", "contacto"),
        ]
        self._vars = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(
                form, text=label, font=FONTS["small"],
                bg=COLORS["bg_dark"], fg=COLORS["text_secondary"]
            ).grid(row=i, column=0, sticky="w", pady=(6, 1))

            if key == "genero":
                var = tk.StringVar(value="Masculino")
                combo = ttk.Combobox(
                    form, textvariable=var,
                    values=["Masculino", "Femenino", "Otro"],
                    state="readonly", width=34, font=FONTS["body"]
                )
                combo.grid(row=i, column=1, sticky="ew", pady=(0, 4), padx=(12, 0))
                self._vars[key] = var
            elif key == "historial":
                var = tk.StringVar()
                txt = tk.Text(
                    form, height=4, width=37, font=FONTS["body"],
                    bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                    insertbackground=COLORS["text_primary"],
                    relief="flat", highlightthickness=1,
                    highlightbackground=COLORS["border"],
                    highlightcolor=COLORS["accent"]
                )
                txt.grid(row=i, column=1, sticky="ew", pady=(0, 4), padx=(12, 0))
                self._vars[key] = txt
            else:
                var = tk.StringVar()
                entry = tk.Entry(
                    form, textvariable=var, width=37, font=FONTS["body"],
                    bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                    insertbackground=COLORS["text_primary"],
                    relief="flat", highlightthickness=1,
                    highlightbackground=COLORS["border"],
                    highlightcolor=COLORS["accent"]
                )
                entry.grid(row=i, column=1, sticky="ew", pady=(0, 4), padx=(12, 0))
                self._vars[key] = var

        form.columnconfigure(1, weight=1)

        # Pre-cargar si es edición
        if self.paciente:
            self._vars["nombre"].set(self.paciente.get("Nombre", ""))
            self._vars["edad"].set(str(self.paciente.get("Edad", "")))
            self._vars["genero"].set(self.paciente.get("Genero", "Masculino"))
            hist = self.paciente.get("HistorialMedico", "")
            self._vars["historial"].delete("1.0", "end")
            self._vars["historial"].insert("1.0", hist or "")
            self._vars["contacto"].set(self.paciente.get("Contacto", ""))

        # ── Botones
        btns = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=14)
        btns.pack(fill="x")

        self._btn(btns, "✓  Guardar", self._guardar, COLORS["accent"]).pack(side="right", padx=(8, 0))
        self._btn(btns, "✕  Cancelar", self.destroy, COLORS["text_muted"]).pack(side="right")

    def _btn(self, parent, text, cmd, color):
        b = tk.Button(
            parent, text=text, command=cmd,
            bg=color, fg=COLORS["text_primary"], font=FONTS["body"],
            relief="flat", padx=16, pady=7, cursor="hand2",
            activebackground=COLORS["accent_hover"], activeforeground=COLORS["text_primary"]
        )
        b.bind("<Enter>", lambda e: b.config(bg=COLORS["accent_hover"]) if color == COLORS["accent"] else None)
        b.bind("<Leave>", lambda e: b.config(bg=color))
        return b

    def _guardar(self):
        nombre = self._vars["nombre"].get().strip()
        edad_str = self._vars["edad"].get().strip()
        genero = self._vars["genero"].get()
        historial = self._vars["historial"].get("1.0", "end").strip()
        contacto = self._vars["contacto"].get().strip()

        if not nombre:
            messagebox.showwarning("Campo requerido", "El nombre del paciente es obligatorio.", parent=self)
            return
        try:
            edad = int(edad_str) if edad_str else 0
            if edad < 0 or edad > 130:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Edad inválida", "Ingrese una edad válida (0–130).", parent=self)
            return

        try:
            if self.paciente:
                db.actualizar_paciente(self.paciente["ID"], nombre, edad, genero, historial, contacto)
                msg = f"✔ Paciente '{nombre}' actualizado exitosamente."
            else:
                db.agregar_paciente(nombre, edad, genero, historial, contacto)
                msg = f"✔ Paciente '{nombre}' registrado exitosamente."
        except Exception as e:
            messagebox.showerror("Error de base de datos", str(e), parent=self)
            return

        self.callback(msg)
        self.destroy()


# ────────────────────────────────────────────────────────────────────────────
# Ventana auxiliar: formulario de Cita
# ────────────────────────────────────────────────────────────────────────────
class VentanaCita(tk.Toplevel):
    def __init__(self, parent, callback, pacientes):
        super().__init__(parent)
        self.callback = callback
        self.pacientes = pacientes
        self.title("Registrar Cita Médica")
        self.configure(bg=COLORS["bg_dark"])
        self.resizable(False, False)
        self.grab_set()
        self._build()
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")

    def _build(self):
        hdr = tk.Frame(self, bg=COLORS["bg_card"], padx=24, pady=18)
        hdr.pack(fill="x")
        tk.Label(
            hdr, text="📅  Registrar Cita Médica",
            font=FONTS["heading"], bg=COLORS["bg_card"], fg=COLORS["text_primary"]
        ).pack(anchor="w")

        form = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=20)
        form.pack(fill="both", expand=True)

        # Paciente
        tk.Label(form, text="Paciente *", font=FONTS["small"],
                 bg=COLORS["bg_dark"], fg=COLORS["text_secondary"]).grid(row=0, column=0, sticky="w", pady=(6,1))
        self._pac_var = tk.StringVar()
        pac_names = [f"{p['ID']} – {p['Nombre']}" for p in self.pacientes]
        ttk.Combobox(form, textvariable=self._pac_var, values=pac_names,
                     state="readonly", width=34, font=FONTS["body"]
                     ).grid(row=0, column=1, sticky="ew", pady=(0,4), padx=(12,0))
        if pac_names:
            self._pac_var.set(pac_names[0])

        # Fecha
        tk.Label(form, text="Fecha y Hora (YYYY-MM-DD HH:MM)", font=FONTS["small"],
                 bg=COLORS["bg_dark"], fg=COLORS["text_secondary"]).grid(row=1, column=0, sticky="w", pady=(6,1))
        self._fecha_var = tk.StringVar(value="2026-08-01 09:00")
        tk.Entry(form, textvariable=self._fecha_var, width=37, font=FONTS["body"],
                 bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                 insertbackground=COLORS["text_primary"], relief="flat",
                 highlightthickness=1, highlightbackground=COLORS["border"],
                 highlightcolor=COLORS["accent"]
                 ).grid(row=1, column=1, sticky="ew", pady=(0,4), padx=(12,0))

        # Médico
        tk.Label(form, text="Médico *", font=FONTS["small"],
                 bg=COLORS["bg_dark"], fg=COLORS["text_secondary"]).grid(row=2, column=0, sticky="w", pady=(6,1))
        self._medico_var = tk.StringVar()
        tk.Entry(form, textvariable=self._medico_var, width=37, font=FONTS["body"],
                 bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                 insertbackground=COLORS["text_primary"], relief="flat",
                 highlightthickness=1, highlightbackground=COLORS["border"],
                 highlightcolor=COLORS["accent"]
                 ).grid(row=2, column=1, sticky="ew", pady=(0,4), padx=(12,0))

        # Motivo
        tk.Label(form, text="Motivo de consulta", font=FONTS["small"],
                 bg=COLORS["bg_dark"], fg=COLORS["text_secondary"]).grid(row=3, column=0, sticky="w", pady=(6,1))
        self._motivo_txt = tk.Text(form, height=3, width=37, font=FONTS["body"],
                                   bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                                   insertbackground=COLORS["text_primary"], relief="flat",
                                   highlightthickness=1, highlightbackground=COLORS["border"],
                                   highlightcolor=COLORS["accent"])
        self._motivo_txt.grid(row=3, column=1, sticky="ew", pady=(0,4), padx=(12,0))

        # Estado
        tk.Label(form, text="Estado", font=FONTS["small"],
                 bg=COLORS["bg_dark"], fg=COLORS["text_secondary"]).grid(row=4, column=0, sticky="w", pady=(6,1))
        self._estado_var = tk.StringVar(value="Pendiente")
        ttk.Combobox(form, textvariable=self._estado_var,
                     values=["Pendiente", "Confirmada", "Cancelada", "Completada"],
                     state="readonly", width=34, font=FONTS["body"]
                     ).grid(row=4, column=1, sticky="ew", pady=(0,4), padx=(12,0))

        form.columnconfigure(1, weight=1)

        btns = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=14)
        btns.pack(fill="x")
        tk.Button(btns, text="✓  Guardar Cita", command=self._guardar,
                  bg=COLORS["accent_info"], fg=COLORS["text_primary"], font=FONTS["body"],
                  relief="flat", padx=16, pady=7, cursor="hand2"
                  ).pack(side="right", padx=(8,0))
        tk.Button(btns, text="✕  Cancelar", command=self.destroy,
                  bg=COLORS["text_muted"], fg=COLORS["text_primary"], font=FONTS["body"],
                  relief="flat", padx=16, pady=7, cursor="hand2"
                  ).pack(side="right")

    def _guardar(self):
        sel = self._pac_var.get()
        if not sel:
            messagebox.showwarning("Campo requerido", "Seleccione un paciente.", parent=self)
            return
        pid = int(sel.split("–")[0].strip())
        fecha = self._fecha_var.get().strip()
        medico = self._medico_var.get().strip()
        motivo = self._motivo_txt.get("1.0", "end").strip()
        estado = self._estado_var.get()

        if not medico:
            messagebox.showwarning("Campo requerido", "Ingrese el nombre del médico.", parent=self)
            return

        try:
            db.agregar_cita(pid, fecha, medico, motivo, estado)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self)
            return

        self.callback("✔ Cita registrada exitosamente.")
        self.destroy()


# ────────────────────────────────────────────────────────────────────────────
# Ventana auxiliar: formulario de Tratamiento
# ────────────────────────────────────────────────────────────────────────────
class VentanaTratamiento(tk.Toplevel):
    def __init__(self, parent, callback, pacientes):
        super().__init__(parent)
        self.callback = callback
        self.pacientes = pacientes
        self.title("Registrar Tratamiento")
        self.configure(bg=COLORS["bg_dark"])
        self.resizable(False, False)
        self.grab_set()
        self._build()
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")

    def _build(self):
        hdr = tk.Frame(self, bg=COLORS["bg_card"], padx=24, pady=18)
        hdr.pack(fill="x")
        tk.Label(hdr, text="💊  Registrar Tratamiento",
                 font=FONTS["heading"], bg=COLORS["bg_card"], fg=COLORS["text_primary"]
                 ).pack(anchor="w")

        form = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=20)
        form.pack(fill="both", expand=True)

        labels = ["Paciente *", "Medicamento *", "Dosis", "Duración", "Fecha Inicio (YYYY-MM-DD)", "Observaciones"]
        self._vars = {}

        for i, label in enumerate(labels):
            tk.Label(form, text=label, font=FONTS["small"],
                     bg=COLORS["bg_dark"], fg=COLORS["text_secondary"]
                     ).grid(row=i, column=0, sticky="w", pady=(6,1))

            if label == "Paciente *":
                var = tk.StringVar()
                pac_names = [f"{p['ID']} – {p['Nombre']}" for p in self.pacientes]
                c = ttk.Combobox(form, textvariable=var, values=pac_names,
                                 state="readonly", width=34, font=FONTS["body"])
                c.grid(row=i, column=1, sticky="ew", pady=(0,4), padx=(12,0))
                if pac_names:
                    var.set(pac_names[0])
                self._vars["paciente"] = var
            elif label == "Observaciones":
                txt = tk.Text(form, height=3, width=37, font=FONTS["body"],
                              bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                              insertbackground=COLORS["text_primary"], relief="flat",
                              highlightthickness=1, highlightbackground=COLORS["border"],
                              highlightcolor=COLORS["accent_purple"])
                txt.grid(row=i, column=1, sticky="ew", pady=(0,4), padx=(12,0))
                self._vars["observaciones"] = txt
            else:
                var = tk.StringVar()
                if label == "Fecha Inicio (YYYY-MM-DD)":
                    var.set("2026-07-29")
                e = tk.Entry(form, textvariable=var, width=37, font=FONTS["body"],
                             bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                             insertbackground=COLORS["text_primary"], relief="flat",
                             highlightthickness=1, highlightbackground=COLORS["border"],
                             highlightcolor=COLORS["accent_purple"])
                e.grid(row=i, column=1, sticky="ew", pady=(0,4), padx=(12,0))
                key_map = {
                    "Medicamento *": "medicamento",
                    "Dosis": "dosis",
                    "Duración": "duracion",
                    "Fecha Inicio (YYYY-MM-DD)": "fecha"
                }
                self._vars[key_map[label]] = var

        form.columnconfigure(1, weight=1)

        btns = tk.Frame(self, bg=COLORS["bg_dark"], padx=28, pady=14)
        btns.pack(fill="x")
        tk.Button(btns, text="✓  Guardar", command=self._guardar,
                  bg=COLORS["accent_purple"], fg=COLORS["text_primary"], font=FONTS["body"],
                  relief="flat", padx=16, pady=7, cursor="hand2"
                  ).pack(side="right", padx=(8,0))
        tk.Button(btns, text="✕  Cancelar", command=self.destroy,
                  bg=COLORS["text_muted"], fg=COLORS["text_primary"], font=FONTS["body"],
                  relief="flat", padx=16, pady=7, cursor="hand2"
                  ).pack(side="right")

    def _guardar(self):
        sel = self._vars["paciente"].get()
        if not sel:
            messagebox.showwarning("Campo requerido", "Seleccione un paciente.", parent=self)
            return
        pid = int(sel.split("–")[0].strip())
        med = self._vars["medicamento"].get().strip()
        if not med:
            messagebox.showwarning("Campo requerido", "Ingrese el medicamento.", parent=self)
            return

        try:
            db.agregar_tratamiento(
                pid, med,
                self._vars["dosis"].get().strip(),
                self._vars["duracion"].get().strip(),
                self._vars["observaciones"].get("1.0","end").strip(),
                self._vars["fecha"].get().strip()
            )
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self)
            return

        self.callback("✔ Tratamiento registrado exitosamente.")
        self.destroy()


# ────────────────────────────────────────────────────────────────────────────
# Ventana de Reporte / Informe
# ────────────────────────────────────────────────────────────────────────────
class VentanaReporte(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("📊 Informe General – SaludTotal")
        self.configure(bg=COLORS["bg_dark"])
        self.geometry("700x560")
        self.resizable(False, False)
        self.grab_set()
        self._build()
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")

    def _build(self):
        # Encabezado
        hdr = tk.Frame(self, bg=COLORS["bg_card"], padx=28, pady=20)
        hdr.pack(fill="x")
        tk.Label(hdr, text="📊  Informe General de la Clínica",
                 font=FONTS["heading"], bg=COLORS["bg_card"], fg=COLORS["text_primary"]
                 ).pack(anchor="w")
        tk.Label(hdr, text="Clínica SaludTotal · Estadísticas en Tiempo Real",
                 font=FONTS["small"], bg=COLORS["bg_card"], fg=COLORS["text_secondary"]
                 ).pack(anchor="w")

        try:
            stats = db.reporte_resumen()
        except Exception as e:
            tk.Label(self, text=f"Error al obtener datos:\n{e}",
                     bg=COLORS["bg_dark"], fg=COLORS["accent_danger"], font=FONTS["body"]
                     ).pack(pady=40)
            return

        # Tarjetas KPI
        kpi_frame = tk.Frame(self, bg=COLORS["bg_dark"])
        kpi_frame.pack(fill="x", padx=28, pady=(20, 8))

        kpis = [
            ("👥", "Pacientes\nRegistrados",  str(stats["total_pacientes"]),  COLORS["accent"]),
            ("📅", "Total\nCitas",            str(stats["total_citas"]),       COLORS["accent_info"]),
            ("⏳", "Citas\nPendientes",       str(stats["citas_pendientes"]),  COLORS["accent_warning"]),
            ("💊", "Tratamientos",            str(stats["total_tratamientos"]), COLORS["accent_purple"]),
        ]
        for icon, label, value, color in kpis:
            card = tk.Frame(kpi_frame, bg=COLORS["bg_card"], padx=16, pady=14,
                            highlightthickness=1, highlightbackground=color)
            card.pack(side="left", expand=True, fill="both", padx=6)
            tk.Label(card, text=icon, font=FONTS["icon"], bg=COLORS["bg_card"], fg=color).pack()
            tk.Label(card, text=value, font=("Segoe UI", 26, "bold"), bg=COLORS["bg_card"], fg=color).pack()
            tk.Label(card, text=label, font=FONTS["small"], bg=COLORS["bg_card"],
                     fg=COLORS["text_secondary"], justify="center").pack()

        sep = tk.Frame(self, bg=COLORS["border"], height=1)
        sep.pack(fill="x", padx=28, pady=12)

        # Detalles adicionales
        det_frame = tk.Frame(self, bg=COLORS["bg_dark"])
        det_frame.pack(fill="both", expand=True, padx=28)
        det_frame.columnconfigure((0, 1), weight=1)

        # Distribución por género
        gen_card = tk.Frame(det_frame, bg=COLORS["bg_card"], padx=18, pady=14,
                            highlightthickness=1, highlightbackground=COLORS["border"])
        gen_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=4)
        tk.Label(gen_card, text="👤  Distribución por Género",
                 font=FONTS["subhead"], bg=COLORS["bg_card"], fg=COLORS["text_primary"]
                 ).pack(anchor="w", pady=(0, 8))
        for g in stats["distribucion_genero"]:
            row = tk.Frame(gen_card, bg=COLORS["bg_card"])
            row.pack(fill="x", pady=2)
            tk.Label(row, text=g["Genero"], font=FONTS["body"],
                     bg=COLORS["bg_card"], fg=COLORS["text_secondary"], width=12, anchor="w"
                     ).pack(side="left")
            tk.Label(row, text=str(g["cantidad"]), font=("Segoe UI", 11, "bold"),
                     bg=COLORS["bg_card"], fg=COLORS["accent"]).pack(side="left")

        # Promedio edad
        age_card = tk.Frame(det_frame, bg=COLORS["bg_card"], padx=18, pady=14,
                            highlightthickness=1, highlightbackground=COLORS["border"])
        age_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=4)
        tk.Label(age_card, text="📈  Estadísticas de Edad",
                 font=FONTS["subhead"], bg=COLORS["bg_card"], fg=COLORS["text_primary"]
                 ).pack(anchor="w", pady=(0, 8))
        tk.Label(age_card, text="Promedio de edad:", font=FONTS["body"],
                 bg=COLORS["bg_card"], fg=COLORS["text_secondary"]).pack(anchor="w")
        tk.Label(age_card, text=f"{stats['promedio_edad']} años",
                 font=("Segoe UI", 24, "bold"), bg=COLORS["bg_card"], fg=COLORS["accent_info"]
                 ).pack(anchor="w")

        # Botón cerrar
        tk.Button(self, text="✕  Cerrar Informe", command=self.destroy,
                  bg=COLORS["accent_danger"], fg=COLORS["text_primary"], font=FONTS["body"],
                  relief="flat", padx=20, pady=8, cursor="hand2"
                  ).pack(pady=(16, 20))


# ────────────────────────────────────────────────────────────────────────────
# Aplicación principal
# ────────────────────────────────────────────────────────────────────────────
class AppSaludTotal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SaludTotal – Gestión de Pacientes")
        self.geometry("1280x780")
        self.minsize(1100, 680)
        self.configure(bg=COLORS["bg_dark"])

        self._setup_styles()
        self._build_ui()
        self._cargar_pacientes()

    # ── Estilos ttk ─────────────────────────────────────────────────────────
    def _setup_styles(self):
        s = ttk.Style(self)
        s.theme_use("clam")

        # Treeview general
        s.configure("Custom.Treeview",
                    background=COLORS["bg_card"],
                    foreground=COLORS["text_primary"],
                    fieldbackground=COLORS["bg_card"],
                    borderwidth=0,
                    font=FONTS["body"],
                    rowheight=32)
        s.configure("Custom.Treeview.Heading",
                    background=COLORS["header_bg"],
                    foreground=COLORS["text_secondary"],
                    relief="flat",
                    font=FONTS["subhead"])
        s.map("Custom.Treeview",
              background=[("selected", COLORS["row_select"])],
              foreground=[("selected", COLORS["text_primary"])])

        # Combobox
        s.configure("TCombobox",
                    fieldbackground=COLORS["bg_input"],
                    background=COLORS["bg_input"],
                    foreground=COLORS["text_primary"],
                    selectbackground=COLORS["accent"],
                    selectforeground=COLORS["text_primary"])

        # Scrollbar
        s.configure("Custom.Vertical.TScrollbar",
                    background=COLORS["bg_card"],
                    troughcolor=COLORS["bg_dark"],
                    arrowcolor=COLORS["text_muted"])

        # Notebook
        s.configure("Custom.TNotebook", background=COLORS["bg_dark"], borderwidth=0)
        s.configure("Custom.TNotebook.Tab",
                    background=COLORS["bg_card"],
                    foreground=COLORS["text_secondary"],
                    padding=[16, 8],
                    font=FONTS["body"])
        s.map("Custom.TNotebook.Tab",
              background=[("selected", COLORS["bg_dark"])],
              foreground=[("selected", COLORS["accent"])])

    # ── Interfaz principal ───────────────────────────────────────────────────
    def _build_ui(self):
        # ── Sidebar izquierdo
        self._sidebar()

        # ── Área principal (notebook)
        main = tk.Frame(self, bg=COLORS["bg_dark"])
        main.pack(side="left", fill="both", expand=True)

        # Barra superior con título + búsqueda
        self._topbar(main)

        # Notebook con pestañas
        self.notebook = ttk.Notebook(main, style="Custom.TNotebook")
        self.notebook.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        # Pestaña 1: Pacientes
        self._tab_pacientes()

        # Pestaña 2: Citas
        self._tab_citas()

        # Pestaña 3: Tratamientos
        self._tab_tratamientos()

        # Barra de estado
        self.status_var = tk.StringVar(value="✔ Aplicación iniciada. Conectado a la base de datos.")
        status_bar = tk.Frame(self, bg=COLORS["bg_sidebar"], height=28)
        status_bar.pack(side="bottom", fill="x")
        tk.Label(status_bar, textvariable=self.status_var, font=FONTS["small"],
                 bg=COLORS["bg_sidebar"], fg=COLORS["text_secondary"], padx=16
                 ).pack(side="left", fill="y")
        tk.Label(status_bar, text="Clínica SaludTotal © 2026", font=FONTS["small"],
                 bg=COLORS["bg_sidebar"], fg=COLORS["text_muted"], padx=16
                 ).pack(side="right", fill="y")

    def _sidebar(self):
        sidebar = tk.Frame(self, bg=COLORS["bg_sidebar"], width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Logo / Marca
        logo_frame = tk.Frame(sidebar, bg=COLORS["bg_sidebar"], pady=24, padx=16)
        logo_frame.pack(fill="x")
        tk.Label(logo_frame, text="🏥", font=("Segoe UI Emoji", 32),
                 bg=COLORS["bg_sidebar"], fg=COLORS["accent"]).pack()
        tk.Label(logo_frame, text="SaludTotal", font=("Segoe UI", 15, "bold"),
                 bg=COLORS["bg_sidebar"], fg=COLORS["text_primary"]).pack()
        tk.Label(logo_frame, text="Sistema de Gestión Clínica", font=FONTS["small"],
                 bg=COLORS["bg_sidebar"], fg=COLORS["text_secondary"], wraplength=180, justify="center"
                 ).pack(pady=(2, 0))

        tk.Frame(sidebar, bg=COLORS["border"], height=1).pack(fill="x", padx=12, pady=8)

        # Menú de navegación
        nav_items = [
            ("👥  Pacientes",     0, COLORS["accent"]),
            ("📅  Citas",         1, COLORS["accent_info"]),
            ("💊  Tratamientos",  2, COLORS["accent_purple"]),
        ]
        for label, tab_idx, color in nav_items:
            btn = tk.Button(
                sidebar, text=label, font=FONTS["body"],
                bg=COLORS["bg_sidebar"], fg=COLORS["text_secondary"],
                relief="flat", anchor="w", padx=20, pady=10, cursor="hand2",
                command=lambda i=tab_idx: self.notebook.select(i),
                activebackground=COLORS["bg_card"], activeforeground=color
            )
            btn.pack(fill="x", padx=8, pady=2)
            btn.bind("<Enter>", lambda e, b=btn, c=color: b.config(fg=c, bg=COLORS["bg_card"]))
            btn.bind("<Leave>", lambda e, b=btn: b.config(fg=COLORS["text_secondary"], bg=COLORS["bg_sidebar"]))

        tk.Frame(sidebar, bg=COLORS["border"], height=1).pack(fill="x", padx=12, pady=12)

        # Botón informe
        btn_rep = tk.Button(
            sidebar, text="📊  Ver Informe", font=FONTS["body"],
            bg=COLORS["bg_card"], fg=COLORS["accent_warning"],
            relief="flat", padx=20, pady=10, cursor="hand2",
            command=self._mostrar_reporte,
            activebackground=COLORS["bg_input"], activeforeground=COLORS["accent_warning"]
        )
        btn_rep.pack(fill="x", padx=8)
        btn_rep.bind("<Enter>", lambda e: btn_rep.config(bg=COLORS["bg_input"]))
        btn_rep.bind("<Leave>", lambda e: btn_rep.config(bg=COLORS["bg_card"]))

        # Versión al final
        tk.Label(sidebar, text="v1.0.0 · Python + MySQL",
                 font=FONTS["small"], bg=COLORS["bg_sidebar"],
                 fg=COLORS["text_muted"]).pack(side="bottom", pady=12)

    def _topbar(self, parent):
        topbar = tk.Frame(parent, bg=COLORS["bg_card"], height=60, padx=24, pady=10)
        topbar.pack(fill="x", pady=(0, 1))

        tk.Label(topbar, text="Panel de Control",
                 font=FONTS["heading"], bg=COLORS["bg_card"], fg=COLORS["text_primary"]
                 ).pack(side="left")

        # Búsqueda
        search_frame = tk.Frame(topbar, bg=COLORS["bg_input"],
                                highlightthickness=1, highlightbackground=COLORS["border"])
        search_frame.pack(side="right")
        tk.Label(search_frame, text="🔍", font=FONTS["icon"],
                 bg=COLORS["bg_input"], fg=COLORS["text_muted"]
                 ).pack(side="left", padx=(8, 4))
        self._search_var = tk.StringVar()
        self._search_var.trace("w", lambda *a: self._buscar())
        tk.Entry(search_frame, textvariable=self._search_var, width=22, font=FONTS["body"],
                 bg=COLORS["bg_input"], fg=COLORS["text_primary"],
                 insertbackground=COLORS["text_primary"], relief="flat",
                 ).pack(side="left", pady=6, padx=(0, 8))

    # ── Tab 1: Pacientes ─────────────────────────────────────────────────────
    def _tab_pacientes(self):
        frame = tk.Frame(self.notebook, bg=COLORS["bg_dark"])
        self.notebook.add(frame, text="  👥  Pacientes  ")

        # Barra de acciones
        action_bar = tk.Frame(frame, bg=COLORS["bg_dark"], pady=12, padx=4)
        action_bar.pack(fill="x")

        self._make_btn(action_bar, "➕  Nuevo Paciente", self._nuevo_paciente,
                       COLORS["accent"]).pack(side="left", padx=6)
        self._make_btn(action_bar, "✏️  Editar", self._editar_paciente,
                       COLORS["accent_info"]).pack(side="left", padx=(0, 6))
        self._make_btn(action_bar, "🗑  Eliminar", self._eliminar_paciente,
                       COLORS["accent_danger"]).pack(side="left")
        self._make_btn(action_bar, "🔄  Actualizar", self._cargar_pacientes,
                       COLORS["text_muted"]).pack(side="right", padx=6)

        # Tabla
        cols = ("ID", "Nombre", "Edad", "Género", "Historial Médico", "Contacto", "Registrado")
        self.tree_pac = self._make_treeview(frame, cols)
        self.tree_pac.column("ID",             width=50,  stretch=False)
        self.tree_pac.column("Nombre",         width=180)
        self.tree_pac.column("Edad",           width=60,  stretch=False)
        self.tree_pac.column("Género",         width=90,  stretch=False)
        self.tree_pac.column("Historial Médico", width=200)
        self.tree_pac.column("Contacto",       width=180)
        self.tree_pac.column("Registrado",     width=140, stretch=False)

    # ── Tab 2: Citas ─────────────────────────────────────────────────────────
    def _tab_citas(self):
        frame = tk.Frame(self.notebook, bg=COLORS["bg_dark"])
        self.notebook.add(frame, text="  📅  Citas  ")

        action_bar = tk.Frame(frame, bg=COLORS["bg_dark"], pady=12, padx=4)
        action_bar.pack(fill="x")

        self._make_btn(action_bar, "📅  Nueva Cita", self._nueva_cita,
                       COLORS["accent_info"]).pack(side="left", padx=6)
        self._make_btn(action_bar, "✓  Marcar Completada", self._completar_cita,
                       COLORS["accent"]).pack(side="left", padx=(0, 6))
        self._make_btn(action_bar, "🗑  Eliminar", self._eliminar_cita,
                       COLORS["accent_danger"]).pack(side="left")
        self._make_btn(action_bar, "🔄  Actualizar", self._cargar_citas,
                       COLORS["text_muted"]).pack(side="right", padx=6)

        cols = ("ID", "Paciente", "Fecha y Hora", "Médico", "Motivo", "Estado")
        self.tree_cita = self._make_treeview(frame, cols)
        self.tree_cita.column("ID",          width=50,  stretch=False)
        self.tree_cita.column("Paciente",    width=180)
        self.tree_cita.column("Fecha y Hora",width=150, stretch=False)
        self.tree_cita.column("Médico",      width=160)
        self.tree_cita.column("Motivo",      width=220)
        self.tree_cita.column("Estado",      width=110, stretch=False)

        # Tags de color por estado
        self.tree_cita.tag_configure("Pendiente",  foreground=COLORS["accent_warning"])
        self.tree_cita.tag_configure("Confirmada", foreground=COLORS["accent_info"])
        self.tree_cita.tag_configure("Completada", foreground=COLORS["accent"])
        self.tree_cita.tag_configure("Cancelada",  foreground=COLORS["accent_danger"])

    # ── Tab 3: Tratamientos ──────────────────────────────────────────────────
    def _tab_tratamientos(self):
        frame = tk.Frame(self.notebook, bg=COLORS["bg_dark"])
        self.notebook.add(frame, text="  💊  Tratamientos  ")

        action_bar = tk.Frame(frame, bg=COLORS["bg_dark"], pady=12, padx=4)
        action_bar.pack(fill="x")

        self._make_btn(action_bar, "💊  Nuevo Tratamiento", self._nuevo_tratamiento,
                       COLORS["accent_purple"]).pack(side="left", padx=6)
        self._make_btn(action_bar, "🗑  Eliminar", self._eliminar_tratamiento,
                       COLORS["accent_danger"]).pack(side="left")
        self._make_btn(action_bar, "🔄  Actualizar", self._cargar_tratamientos,
                       COLORS["text_muted"]).pack(side="right", padx=6)

        cols = ("ID", "Paciente", "Medicamento", "Dosis", "Duración", "Observaciones", "Inicio")
        self.tree_trat = self._make_treeview(frame, cols)
        self.tree_trat.column("ID",          width=50,  stretch=False)
        self.tree_trat.column("Paciente",    width=160)
        self.tree_trat.column("Medicamento", width=180)
        self.tree_trat.column("Dosis",       width=140)
        self.tree_trat.column("Duración",    width=120)
        self.tree_trat.column("Observaciones", width=200)
        self.tree_trat.column("Inicio",      width=100, stretch=False)

    # ── Helpers de UI ────────────────────────────────────────────────────────
    def _make_treeview(self, parent, columns):
        wrapper = tk.Frame(parent, bg=COLORS["bg_dark"])
        wrapper.pack(fill="both", expand=True, padx=4, pady=(0, 4))

        tree = ttk.Treeview(wrapper, columns=columns, show="headings",
                            style="Custom.Treeview", selectmode="browse")
        for col in columns:
            tree.heading(col, text=col)

        scroll_y = ttk.Scrollbar(wrapper, orient="vertical", command=tree.yview,
                                 style="Custom.Vertical.TScrollbar")
        tree.configure(yscrollcommand=scroll_y.set)

        tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        # Colores alternos de filas
        tree.tag_configure("odd",  background=COLORS["row_odd"])
        tree.tag_configure("even", background=COLORS["row_even"])

        return tree

    def _make_btn(self, parent, text, cmd, color):
        btn = tk.Button(parent, text=text, command=cmd,
                        bg=color, fg=COLORS["text_primary"], font=FONTS["body"],
                        relief="flat", padx=14, pady=7, cursor="hand2",
                        activebackground=COLORS["bg_input"],
                        activeforeground=COLORS["text_primary"])
        btn.bind("<Enter>", lambda e: btn.config(bg=COLORS["bg_input"]))
        btn.bind("<Leave>", lambda e: btn.config(bg=color))
        return btn

    def _set_status(self, msg, color=COLORS["accent"]):
        self.status_var.set(msg)

    # ── Carga de datos ───────────────────────────────────────────────────────
    def _cargar_pacientes(self, msg=None):
        try:
            pacientes = db.obtener_pacientes()
        except Exception as e:
            messagebox.showerror("Error BD", str(e))
            return
        self.tree_pac.delete(*self.tree_pac.get_children())
        for i, p in enumerate(pacientes):
            tag = "even" if i % 2 == 0 else "odd"
            fecha = str(p.get("FechaRegistro", ""))[:10]
            self.tree_pac.insert("", "end", iid=str(p["ID"]), tags=(tag,),
                                 values=(p["ID"], p["Nombre"], p["Edad"], p["Genero"],
                                         p["HistorialMedico"], p["Contacto"], fecha))
        if msg:
            self._set_status(msg)
        else:
            self._set_status(f"✔ {len(pacientes)} paciente(s) cargado(s).")

    def _cargar_citas(self, msg=None):
        try:
            citas = db.obtener_citas()
        except Exception as e:
            messagebox.showerror("Error BD", str(e))
            return
        self.tree_cita.delete(*self.tree_cita.get_children())
        for i, c in enumerate(citas):
            estado = c.get("Estado", "")
            fecha = str(c.get("FechaCita", ""))[:16]
            self.tree_cita.insert("", "end", iid=str(c["ID"]), tags=(estado,),
                                  values=(c["ID"], c["Nombre"], fecha, c["Medico"],
                                          c["Motivo"], estado))
        if msg:
            self._set_status(msg)

    def _cargar_tratamientos(self, msg=None):
        try:
            trats = db.obtener_tratamientos()
        except Exception as e:
            messagebox.showerror("Error BD", str(e))
            return
        self.tree_trat.delete(*self.tree_trat.get_children())
        for i, t in enumerate(trats):
            tag = "even" if i % 2 == 0 else "odd"
            self.tree_trat.insert("", "end", iid=str(t["ID"]), tags=(tag,),
                                  values=(t["ID"], t["Nombre"], t["Medicamento"],
                                          t["Dosis"], t["Duracion"], t["Observaciones"],
                                          str(t.get("FechaInicio", ""))[:10]))
        if msg:
            self._set_status(msg)

    # ── Acciones: Pacientes ──────────────────────────────────────────────────
    def _nuevo_paciente(self):
        VentanaPaciente(self, callback=self._cargar_pacientes)

    def _editar_paciente(self):
        sel = self.tree_pac.selection()
        if not sel:
            messagebox.showinfo("Sin selección", "Seleccione un paciente para editar.")
            return
        pid = int(sel[0])
        try:
            pac = db.obtener_paciente_por_id(pid)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        VentanaPaciente(self, callback=self._cargar_pacientes, paciente=pac)

    def _eliminar_paciente(self):
        sel = self.tree_pac.selection()
        if not sel:
            messagebox.showinfo("Sin selección", "Seleccione un paciente para eliminar.")
            return
        pid = int(sel[0])
        nombre = self.tree_pac.item(sel[0])["values"][1]
        if not messagebox.askyesno("Confirmar eliminación",
                                   f"¿Está seguro de eliminar al paciente '{nombre}'?\n"
                                   "Esta acción también eliminará sus citas y tratamientos."):
            return
        try:
            db.eliminar_paciente(pid)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self._cargar_pacientes(f"🗑 Paciente '{nombre}' eliminado.")

    # ── Acciones: Citas ──────────────────────────────────────────────────────
    def _nueva_cita(self):
        try:
            pacientes = db.obtener_pacientes()
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        VentanaCita(self, callback=lambda msg: (self._cargar_citas(msg),), pacientes=pacientes)

    def _completar_cita(self):
        sel = self.tree_cita.selection()
        if not sel:
            messagebox.showinfo("Sin selección", "Seleccione una cita para marcar como completada.")
            return
        cid = int(sel[0])
        try:
            db.actualizar_estado_cita(cid, "Completada")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self._cargar_citas("✔ Cita marcada como Completada.")

    def _eliminar_cita(self):
        sel = self.tree_cita.selection()
        if not sel:
            messagebox.showinfo("Sin selección", "Seleccione una cita para eliminar.")
            return
        cid = int(sel[0])
        if not messagebox.askyesno("Confirmar", "¿Eliminar esta cita?"):
            return
        try:
            db.eliminar_cita(cid)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self._cargar_citas("🗑 Cita eliminada.")

    # ── Acciones: Tratamientos ───────────────────────────────────────────────
    def _nuevo_tratamiento(self):
        try:
            pacientes = db.obtener_pacientes()
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        VentanaTratamiento(self, callback=lambda msg: (self._cargar_tratamientos(msg),),
                           pacientes=pacientes)

    def _eliminar_tratamiento(self):
        sel = self.tree_trat.selection()
        if not sel:
            messagebox.showinfo("Sin selección", "Seleccione un tratamiento para eliminar.")
            return
        tid = int(sel[0])
        if not messagebox.askyesno("Confirmar", "¿Eliminar este tratamiento?"):
            return
        try:
            db.eliminar_tratamiento(tid)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self._cargar_tratamientos("🗑 Tratamiento eliminado.")

    # ── Búsqueda en vivo ─────────────────────────────────────────────────────
    def _buscar(self):
        filtro = self._search_var.get().strip()
        try:
            pacientes = db.obtener_pacientes(filtro=filtro)
        except Exception:
            return
        self.tree_pac.delete(*self.tree_pac.get_children())
        for i, p in enumerate(pacientes):
            tag = "even" if i % 2 == 0 else "odd"
            fecha = str(p.get("FechaRegistro", ""))[:10]
            self.tree_pac.insert("", "end", iid=str(p["ID"]), tags=(tag,),
                                 values=(p["ID"], p["Nombre"], p["Edad"], p["Genero"],
                                         p["HistorialMedico"], p["Contacto"], fecha))

    # ── Informe general ──────────────────────────────────────────────────────
    def _mostrar_reporte(self):
        VentanaReporte(self)


# ────────────────────────────────────────────────────────────────────────────
# Punto de entrada
# ────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Verificar dependencia mysql.connector
    try:
        import mysql.connector
    except ImportError:
        print("=" * 60)
        print("ERROR: mysql-connector-python no está instalado.")
        print("Ejecute: pip install mysql-connector-python")
        print("=" * 60)
        input("Presione Enter para salir...")
        sys.exit(1)

    # Intentar inicializar la base de datos
    try:
        db.inicializar_bd()
        print("✔ Base de datos verificada/inicializada correctamente.")
    except Exception as e:
        import tkinter as tk_init
        root_err = tk_init.Tk()
        root_err.withdraw()
        messagebox.showerror(
            "Error de Conexión",
            f"No se pudo conectar a MySQL:\n\n{e}\n\n"
            "Verifique que MySQL esté ejecutándose y edite las\n"
            "credenciales en database.py (DB_CONFIG)."
        )
        root_err.destroy()
        sys.exit(1)

    app = AppSaludTotal()
    # Cargar citas y tratamientos al inicio
    app._cargar_citas()
    app._cargar_tratamientos()
    app.mainloop()
