#!/usr/bin/env python3
"""MiBOX4 Optimizer - interfaz multiplataforma (Windows, macOS y Linux) con Tkinter.

Optimiza la Xiaomi Mi Box S / "Mi Box 4" (MIBOX4, Android TV 9) por adb: aviso de seguridad con selector
de idioma, conexión, pasos con una casilla por app, copia de seguridad, diario y deshacer. Las operaciones
con la MIBOX4 van en un hilo aparte, así que la ventana nunca se congela.

Uso:  python3 MiBOX4Optimizer.py [--lang es|en|de|fr|it|pt|ro|pl|tr|ru|ar]
Autor:   GAMUSINO
Versión: 1.5
"""

import argparse
import base64
import ipaddress
import os
import queue
import struct
import sys
import threading
import tkinter as tk
import zlib
from tkinter import font as tkfont
from tkinter import messagebox, ttk

import mibox4_core as core   # está en la misma carpeta (Python añade la carpeta del script a sys.path)

TK_MINIMO = 8.6   # imágenes PNG y temas ttk modernos; el Python que trae macOS de serie lleva Tk 8.5

if core.SISTEMA == "Windows":
    try:   # nítida en pantallas con escala (125 %, 150 %...)
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass

# ------------------------------------------------------------------ Paleta
C = {
    "fondo": "#eef1f6", "tarjeta": "#ffffff", "borde": "#dfe3ea", "texto": "#1f2937", "suave": "#6b7280",
    "acento": "#4f46e5", "acento2": "#4338ca", "acento_claro": "#eef2ff",
    "ok": "#10b981", "aviso": "#f59e0b", "error": "#ef4444", "neutro": "#9ca3af",
    "grad1": "#1d4ed8", "grad2": "#7c3aed",
    "consola": "#0f172a", "consola_txt": "#e2e8f0",
}
RUEDA = ("<MouseWheel>", "<Button-4>", "<Button-5>")
COLOR_LOG = {"explain": "#94a3b8", "cmd": "#60a5fa", "out": "#e2e8f0", "ok": "#34d399", "warn": "#fbbf24",
             "error": "#f87171", "dim": "#64748b", "title": "#c4b5fd", "info": "#e2e8f0"}


def _rgb(c):
    """'#rrggbb' -> (r, g, b)."""
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def mezclar(c1, c2, f):
    """Color intermedio entre c1 (f=0) y c2 (f=1)."""
    r, g, b = (int(a + (z - a) * f) for a, z in zip(_rgb(c1), _rgb(c2)))
    return f"#{r:02x}{g:02x}{b:02x}"


def png_base64(ancho, alto, filas):
    """PNG RGBA mínimo (sin librerías): filas = lista de bytes RGBA por fila."""
    def trozo(tipo, datos):
        return struct.pack(">I", len(datos)) + tipo + datos + struct.pack(">I", zlib.crc32(tipo + datos) & 0xFFFFFFFF)
    crudo = b"".join(b"\x00" + f for f in filas)
    png = (b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", struct.pack(">IIBBBBB", ancho, alto, 8, 6, 0, 0, 0)) +
           trozo(b"IDAT", zlib.compress(crudo, 9)) + trozo(b"IEND", b""))
    return base64.b64encode(png)


def casilla_png(lado, marcada, relleno, borde, marca="#ffffff", margen=0):
    """Casilla redondeada con suavizado (4x4 muestras por píxel); si está marcada, con un check blanco.
    `margen`: píxeles transparentes a la derecha, para separar la casilla de su texto."""
    r, bw = lado * 0.24, max(1.0, lado * 0.07)
    trazos = [((0.26, 0.53), (0.43, 0.69)), ((0.43, 0.69), (0.75, 0.33))]
    grosor = lado * 0.13
    cr, cb, cm = _rgb(relleno), _rgb(borde), _rgb(marca)

    def dist_caja(x, y):
        h = lado / 2.0 - 0.5
        qx, qy = abs(x - lado / 2.0) - (h - r), abs(y - lado / 2.0) - (h - r)
        return (max(qx, 0) ** 2 + max(qy, 0) ** 2) ** 0.5 + min(max(qx, qy), 0) - r

    def dist_trazo(x, y, a, b):
        ax, ay, bx, by = a[0] * lado, a[1] * lado, b[0] * lado, b[1] * lado
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        return ((x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2) ** 0.5

    filas = []
    for py in range(lado):
        fila = bytearray()
        for px in range(lado):
            acum = [0.0, 0.0, 0.0, 0.0]
            for sy in range(4):
                for sx in range(4):
                    x, y = px + (sx + 0.5) / 4, py + (sy + 0.5) / 4
                    d = dist_caja(x, y)
                    if d > 0:
                        continue
                    if marcada and min(dist_trazo(x, y, *t) for t in trazos) < grosor / 2:
                        col = cm
                    elif marcada or d < -bw:
                        col = cr
                    else:
                        col = cb
                    for i in range(3):
                        acum[i] += col[i]
                    acum[3] += 1
            n = acum[3]
            fila += bytes([int(acum[0] / n), int(acum[1] / n), int(acum[2] / n), int(255 * n / 16)]) if n else b"\x00\x00\x00\x00"
        filas.append(bytes(fila) + b"\x00\x00\x00\x00" * margen)
    return png_base64(lado + margen, lado, filas)


class App:
    def __init__(self, idioma=None):
        cfg = core.leer_config()
        self.T = core.Textos(idioma or cfg.get("idioma") or core.idioma_sistema())
        self.cfg = {"ultimaIp": cfg.get("ultimaIp", ""), "idioma": self.T.codigo}
        self.cola = queue.Queue()
        self.nucleo = core.Nucleo(self.T, registro=lambda texto, tipo: self.cola.put(("log", texto, tipo)))
        self.ocupado = False
        self.copia_hecha = False
        self.aceptado = False         # dispositivo compatible o aceptado por el usuario
        self.estado = "none"          # none | notAuth | noConn | connected
        self.vpn = []
        self.paso_sel = 0
        self.texto_bienvenida = None  # si el registro no ha cambiado, la bienvenida se reescribe al cambiar de idioma
        self.img_icono = self.img_cabecera = None

        self.root = tk.Tk()
        self.root.withdraw()
        self.escala = self.root.winfo_fpixels("1i") / 96.0
        self._fuentes()
        self._estilos()
        self._icono()
        self._construir()
        self.root.after(50, self._procesar_cola)
        self.root.protocol("WM_DELETE_WINDOW", self._cerrar)

    def _cerrar(self):
        if self.ocupado and not messagebox.askyesno(self.t("dlg.notice"), self.t("dlg.busyClose"), icon="warning", parent=self.root):
            return
        self.root.destroy()

    # ------------------------------------------------------------------ utilidades
    def t(self, clave, *v):
        return self.T.t(clave, *v)

    def px(self, v):
        return round(v * self.escala)

    def _fuentes(self):
        familias = set(tkfont.families(self.root))
        preferidas = {"Windows": ["Segoe UI"], "Darwin": ["SF Pro Text", "Helvetica Neue"], "Linux": ["Ubuntu", "Cantarell", "Noto Sans", "DejaVu Sans"]}
        fam = next((f for f in preferidas.get(core.SISTEMA, []) if f in familias), tkfont.nametofont("TkDefaultFont").actual("family"))
        mono = next((f for f in ["Cascadia Mono", "Consolas", "SF Mono", "Menlo", "DejaVu Sans Mono", "Monospace"] if f in familias), "TkFixedFont")
        self.f = {
            "base": (fam, 10), "peq": (fam, 9), "negrita": (fam, 10, "bold"), "titulo_tarjeta": (fam, 11, "bold"),
            "cabecera": (fam, 18, "bold"), "subcabecera": (fam, 10), "boton": (fam, 10, "bold"), "mono": (mono, 9),
            "mono_b": (mono, 9, "bold"),
        }
        tkfont.nametofont("TkDefaultFont").configure(family=fam, size=10)

    def _estilos(self):
        s = ttk.Style(self.root)
        s.theme_use("clam")   # mismo aspecto en Windows, macOS y Linux
        s.configure(".", background=C["fondo"], foreground=C["texto"], font=self.f["base"])
        s.configure("Tarjeta.TFrame", background=C["tarjeta"])
        s.configure("Fondo.TFrame", background=C["fondo"])
        s.configure("Tarjeta.TLabel", background=C["tarjeta"], foreground=C["texto"])
        s.configure("Suave.TLabel", background=C["tarjeta"], foreground=C["suave"], font=self.f["peq"])
        s.configure("Titulo.TLabel", background=C["tarjeta"], foreground=C["texto"], font=self.f["titulo_tarjeta"])
        s.configure("Vpn.TLabel", background=C["tarjeta"], foreground=C["error"], font=self.f["peq"])
        # Casillas propias: cuadrado redondeado índigo con un check blanco (el tema "clam" dibuja una X)
        lado, m = self.px(18), self.px(8)
        self.img_casillas = {
            "on": tk.PhotoImage(data=casilla_png(lado, True, C["acento"], C["acento"], margen=m)),
            "off": tk.PhotoImage(data=casilla_png(lado, False, "#ffffff", "#9ca3af", margen=m)),
            "on_dis": tk.PhotoImage(data=casilla_png(lado, True, "#c7c9f5", "#c7c9f5", margen=m)),
            "off_dis": tk.PhotoImage(data=casilla_png(lado, False, "#f3f4f6", "#d1d5db", margen=m)),
            "off_hover": tk.PhotoImage(data=casilla_png(lado, False, C["acento_claro"], C["acento"], margen=m)),
        }
        i = self.img_casillas
        s.element_create("Bonita.indicator", "image", i["off"], ("selected", "disabled", i["on_dis"]), ("selected", i["on"]),
                         ("disabled", i["off_dis"]), ("active", i["off_hover"]), sticky="")
        for nombre, fondo in (("Tarjeta.TCheckbutton", C["tarjeta"]), ("Fondo.TCheckbutton", C["fondo"])):
            s.layout(nombre, [("Checkbutton.padding", {"sticky": "nswe", "children": [
                ("Bonita.indicator", {"side": "left", "sticky": ""}),
                ("Checkbutton.label", {"side": "left", "sticky": "nswe"})]})])
            s.configure(nombre, background=fondo, foreground=C["texto"], padding=(0, self.px(2)))
            s.map(nombre, background=[("active", fondo)])
        pad = (self.px(14), self.px(7))
        s.configure("Acento.TButton", background=C["acento"], foreground="#ffffff", font=self.f["boton"], borderwidth=0, padding=pad, focuscolor=C["acento"])
        s.map("Acento.TButton", background=[("disabled", "#c7c9f5"), ("pressed", C["acento2"]), ("active", C["acento2"])], foreground=[("disabled", "#ffffff")])
        s.configure("TButton", background="#ffffff", foreground=C["texto"], bordercolor=C["borde"], lightcolor="#ffffff", darkcolor="#ffffff", padding=pad, focuscolor="#ffffff")
        s.map("TButton", background=[("disabled", "#f3f4f6"), ("pressed", C["acento_claro"]), ("active", C["acento_claro"])], foreground=[("disabled", "#b0b5bf")])
        s.configure("Link.TButton", background=C["fondo"], foreground=C["acento"], borderwidth=0, padding=(0, 0), font=self.f["peq"], focuscolor=C["fondo"])
        s.map("Link.TButton", background=[("active", C["fondo"])], foreground=[("active", C["acento2"])])
        s.configure("TEntry", fieldbackground="#ffffff", bordercolor=C["borde"], lightcolor=C["borde"], padding=self.px(5))
        s.configure("TCombobox", fieldbackground="#ffffff", background="#ffffff", bordercolor=C["borde"], arrowcolor=C["suave"],
                    lightcolor="#ffffff", darkcolor="#ffffff", padding=self.px(4))
        s.map("TCombobox", fieldbackground=[("readonly", "#ffffff"), ("disabled", "#f3f4f6")],
              selectbackground=[("readonly", "#ffffff")], selectforeground=[("readonly", C["texto"])],
              background=[("readonly", "#ffffff"), ("active", C["acento_claro"])])
        self.root.option_add("*TCombobox*Listbox.background", "#ffffff")
        self.root.option_add("*TCombobox*Listbox.selectBackground", C["acento"])
        self.root.option_add("*TCombobox*Listbox.font", self.f["base"])
        s.configure("Horizontal.TProgressbar", background=C["acento"], troughcolor=C["borde"], borderwidth=0, thickness=self.px(4))
        s.configure("Vertical.TScrollbar", background=C["borde"], troughcolor=C["tarjeta"], bordercolor=C["tarjeta"], arrowcolor=C["suave"])

    def _icono(self):
        try:
            self.img_icono = tk.PhotoImage(file=os.path.join(core.BASE, "MiBOX4Optimizer.png"))
        except tk.TclError:   # sin icono la app funciona igual
            return
        self.root.iconphoto(True, self.img_icono)
        paso = max(1, round(4 / self.escala))   # 256 px -> ~64 px lógicos en la cabecera
        self.img_cabecera = self.img_icono.subsample(paso)

    def tarjeta(self, padre, **kw):
        marco = tk.Frame(padre, bg=C["borde"], padx=1, pady=1)          # borde fino
        dentro = ttk.Frame(marco, style="Tarjeta.TFrame", padding=self.px(14))
        dentro.pack(fill="both", expand=True)
        marco.grid(**kw)
        return dentro

    # ------------------------------------------------------------------ construcción
    def _construir(self):
        r = self.root
        r.configure(bg=C["fondo"])
        r.geometry(f"{self.px(1180)}x{self.px(900)}")
        r.minsize(self.px(960), self.px(720))
        r.columnconfigure(0, weight=1)
        r.rowconfigure(1, weight=1)

        # --- cabecera con degradado
        self.cab = tk.Canvas(r, height=self.px(86), highlightthickness=0, bd=0)
        self.cab.grid(row=0, column=0, sticky="ew")
        self.cab.bind("<Configure>", lambda _e: self._pintar_cabecera())
        self.cmb_idioma = ttk.Combobox(self.cab, state="readonly", width=12, values=list(core.IDIOMAS.values()))
        self.cmb_idioma.bind("<<ComboboxSelected>>", lambda _e: self._cambiar_idioma(list(core.IDIOMAS)[self.cmb_idioma.current()]))

        cuerpo = ttk.Frame(r, style="Fondo.TFrame", padding=(self.px(16), self.px(12)))
        cuerpo.grid(row=1, column=0, sticky="nsew")
        cuerpo.columnconfigure(0, weight=1)
        cuerpo.rowconfigure(3, weight=1)

        # --- 1. conexión
        c1 = self.tarjeta(cuerpo, row=0, column=0, sticky="ew", pady=(0, self.px(10)))
        c1.columnconfigure(0, weight=1)
        self.lbl_con = ttk.Label(c1, style="Titulo.TLabel")
        self.lbl_con.grid(row=0, column=0, sticky="w")
        fila_estado = ttk.Frame(c1, style="Tarjeta.TFrame")          # punto de color + texto del estado
        fila_estado.grid(row=1, column=0, sticky="ew", pady=(self.px(8), 0))
        self.punto = tk.Canvas(fila_estado, width=self.px(12), height=self.px(12), bg=C["tarjeta"], highlightthickness=0)
        self.punto.pack(side="left")
        self.lbl_estado = ttk.Label(fila_estado, style="Tarjeta.TLabel")
        self.lbl_estado.pack(side="left", padx=(self.px(8), 0))
        fila_ip = ttk.Frame(c1, style="Tarjeta.TFrame")               # IP + botones, cada uno a su ancho
        fila_ip.grid(row=2, column=0, sticky="ew", pady=(self.px(12), 0))
        self.lbl_ip = ttk.Label(fila_ip, style="Tarjeta.TLabel")
        self.lbl_ip.pack(side="left")
        self.var_ip = tk.StringVar(value=self.cfg["ultimaIp"])
        self.ent_ip = ttk.Entry(fila_ip, textvariable=self.var_ip, width=16, font=self.f["base"])
        self.ent_ip.pack(side="left", padx=(self.px(8), self.px(10)))
        self.btn_buscar = ttk.Button(fila_ip, command=self._buscar)
        self.btn_buscar.pack(side="left")
        self.cmb_ips = ttk.Combobox(fila_ip, state="readonly", width=14)
        self.cmb_ips.pack(side="left", padx=(self.px(6), self.px(10)))
        self.cmb_ips.bind("<<ComboboxSelected>>", lambda _e: self.var_ip.set(self.cmb_ips.get()))
        self.btn_conectar = ttk.Button(fila_ip, style="Acento.TButton", command=self._conectar)
        self.btn_conectar.pack(side="left")
        self.lbl_vpn = ttk.Label(fila_ip, style="Vpn.TLabel")
        self.lbl_vpn.pack(side="left", padx=(self.px(14), 0))
        fila_adb = ttk.Frame(c1, style="Tarjeta.TFrame")
        fila_adb.grid(row=3, column=0, sticky="ew", pady=(self.px(10), 0))
        self.lbl_adb = ttk.Label(fila_adb, style="Suave.TLabel")
        self.lbl_adb.pack(side="left")
        self.btn_adb = ttk.Button(fila_adb, command=self._descargar_adb)
        self.btn_adb.pack(side="right")

        # --- 2. pasos
        c2 = self.tarjeta(cuerpo, row=1, column=0, sticky="ew", pady=(0, self.px(10)))
        c2.columnconfigure(1, weight=1)
        self.lbl_pasos = ttk.Label(c2, style="Titulo.TLabel")
        self.lbl_pasos.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, self.px(8)))
        izq = tk.Frame(c2, bg=C["tarjeta"])
        izq.grid(row=1, column=0, sticky="nsw", padx=(0, self.px(14)))
        self.var_pasos, self.filas_paso = [], []
        for i, paso in enumerate(core.PASOS):
            fila = tk.Frame(izq, bg=C["tarjeta"], cursor="hand2")
            fila.pack(fill="x", pady=1)
            var = tk.BooleanVar(value=paso["marcado"])
            chk = ttk.Checkbutton(fila, variable=var, style="Tarjeta.TCheckbutton")
            chk.pack(side="left", padx=(self.px(6), 0), pady=self.px(4))
            lbl = tk.Label(fila, bg=C["tarjeta"], fg=C["texto"], font=self.f["base"], anchor="w", padx=self.px(6), pady=self.px(5))
            lbl.pack(side="left", fill="x", expand=True)
            for w in (fila, lbl):
                w.bind("<Button-1>", lambda _e, n=i: self._seleccionar_paso(n))
            self.var_pasos.append(var)
            self.filas_paso.append((fila, chk, lbl))
        der = tk.Frame(c2, bg=C["tarjeta"])
        der.grid(row=1, column=1, sticky="nsew")
        der.columnconfigure(0, weight=1)
        der.rowconfigure(1, weight=1)
        self.lbl_desc = tk.Label(der, bg=C["acento_claro"], fg=C["texto"], font=self.f["base"], justify="left", anchor="nw",
                                 padx=self.px(12), pady=self.px(10), wraplength=self.px(560))
        self.lbl_desc.grid(row=0, column=0, sticky="ew")
        der.bind("<Configure>", lambda e: self.lbl_desc.configure(wraplength=max(200, e.width - self.px(30))))
        marco_apps = tk.Frame(der, bg=C["borde"], padx=1, pady=1)
        marco_apps.grid(row=1, column=0, sticky="nsew", pady=(self.px(8), 0))
        self.lienzo_apps = tk.Canvas(marco_apps, bg=C["tarjeta"], highlightthickness=0, height=self.px(170))
        barra = ttk.Scrollbar(marco_apps, orient="vertical", command=self.lienzo_apps.yview)
        self.lienzo_apps.configure(yscrollcommand=barra.set)
        self.lienzo_apps.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        self.marco_apps = tk.Frame(self.lienzo_apps, bg=C["tarjeta"])
        self.id_apps = self.lienzo_apps.create_window((0, 0), window=self.marco_apps, anchor="nw")
        self.marco_apps.bind("<Configure>", lambda _e: self.lienzo_apps.configure(scrollregion=self.lienzo_apps.bbox("all")))
        self.lienzo_apps.bind("<Configure>", lambda e: self.lienzo_apps.itemconfigure(self.id_apps, width=e.width))
        # Rueda del ratón solo mientras el puntero está sobre la lista (Windows/macOS: MouseWheel; Linux X11: botones 4 y 5)
        self.lienzo_apps.bind("<Enter>", lambda _e: [self.root.bind_all(ev, self._rueda_apps) for ev in RUEDA])
        self.lienzo_apps.bind("<Leave>", lambda _e: [self.root.unbind_all(ev) for ev in RUEDA])
        self.vars_apps = {}

        # --- 3. acciones
        acc = ttk.Frame(cuerpo, style="Fondo.TFrame")
        acc.grid(row=2, column=0, sticky="ew", pady=(0, self.px(6)))
        self.btn_aplicar = ttk.Button(acc, style="Acento.TButton", command=self._aplicar)
        self.btn_aplicar.pack(side="left")
        self.btn_copia = ttk.Button(acc, command=self._copia)
        self.btn_copia.pack(side="left", padx=(self.px(8), 0))
        self.btn_ultimo = ttk.Button(acc, command=self._deshacer_ultimo)
        self.btn_ultimo.pack(side="left", padx=(self.px(8), 0))
        self.btn_todo = ttk.Button(acc, command=self._deshacer_todo)
        self.btn_todo.pack(side="left", padx=(self.px(8), 0))
        self.btn_play = ttk.Button(acc, command=self._play_store)
        self.btn_play.pack(side="left", padx=(self.px(8), 0))
        self.var_sim = tk.BooleanVar(value=False)
        self.chk_sim = ttk.Checkbutton(acc, variable=self.var_sim, style="Fondo.TCheckbutton", command=self._simulacion)
        self.chk_sim.pack(side="right")
        enlaces = ttk.Frame(cuerpo, style="Fondo.TFrame")
        enlaces.grid(row=4, column=0, sticky="ew", pady=(self.px(6), 0))
        self.lbl_pend = ttk.Label(enlaces, foreground=C["suave"], font=self.f["peq"])
        self.lbl_pend.pack(side="left")
        self.lnk_carpeta = ttk.Button(enlaces, style="Link.TButton", command=self._abrir_carpeta)
        self.lnk_carpeta.pack(side="right")
        self.lnk_compat = ttk.Button(enlaces, style="Link.TButton", command=lambda: self.aviso_seguridad(solo_info=True))
        self.lnk_compat.pack(side="right", padx=(0, self.px(16)))
        self.lnk_manual = ttk.Button(enlaces, style="Link.TButton", command=self._abrir_manual)
        self.lnk_manual.pack(side="right", padx=(0, self.px(16)))

        # --- registro (consola oscura)
        marco_log = tk.Frame(cuerpo, bg=C["consola"])
        marco_log.grid(row=3, column=0, sticky="nsew")
        self.progreso = ttk.Progressbar(marco_log, mode="indeterminate", style="Horizontal.TProgressbar")
        self.log = tk.Text(marco_log, bg=C["consola"], fg=C["consola_txt"], insertbackground=C["consola_txt"], relief="flat",
                           font=self.f["mono"], wrap="word", padx=self.px(12), pady=self.px(10), height=12, bd=0, highlightthickness=0)
        barra_log = ttk.Scrollbar(marco_log, orient="vertical", command=self.log.yview)
        self.log.configure(yscrollcommand=barra_log.set, state="disabled")
        self.log.pack(side="left", fill="both", expand=True)
        barra_log.pack(side="right", fill="y")
        for tipo, color in COLOR_LOG.items():
            self.log.tag_configure(tipo, foreground=color, font=self.f["mono_b"] if tipo == "title" else self.f["mono"])

    def _pintar_cabecera(self):
        cv = self.cab
        cv.delete("all")
        w, h = max(cv.winfo_width(), 2), max(cv.winfo_height(), 2)
        pasos = 64
        for i in range(pasos):
            x0, x1 = w * i / pasos, w * (i + 1) / pasos + 1
            cv.create_rectangle(x0, 0, x1, h, outline="", fill=mezclar(C["grad1"], C["grad2"], i / (pasos - 1)))
        x = self.px(18)
        if self.img_cabecera:
            cv.create_image(x, h // 2, image=self.img_cabecera, anchor="w")
            x += self.img_cabecera.width() + self.px(14)
        cv.create_text(x, h // 2 - self.px(10), text=self.t("app.name"), anchor="w", fill="#ffffff", font=self.f["cabecera"])
        cv.create_text(x, h // 2 + self.px(16), text=f"v{core.VERSION}  ·  {self.t('app.by', core.AUTOR)}",
                       anchor="w", fill="#dbe4ff", font=self.f["subcabecera"])
        cv.create_text(w - self.px(18) - self.cmb_idioma.winfo_reqwidth() - self.px(8), h // 2, text=self.t("ui.lang"),
                       anchor="e", fill="#ffffff", font=self.f["base"])
        cv.create_window(w - self.px(18), h // 2, window=self.cmb_idioma, anchor="e")

    # ------------------------------------------------------------------ textos e idioma
    def aplicar_textos(self):
        rtl = self.T.rtl
        lado = "e" if rtl else "w"
        just = "right" if rtl else "left"
        self.root.title(f"{self.t('app.name')} v{core.VERSION}  -  {self.t('app.by', core.AUTOR)}")
        self.cmb_idioma.current(list(core.IDIOMAS).index(self.T.codigo))
        for w, k in [(self.lbl_con, "ui.grpConn"), (self.lbl_ip, "ui.ip"), (self.btn_buscar, "ui.btnSearch"),
                     (self.btn_conectar, "ui.btnConnect"), (self.btn_adb, "ui.btnAdb"), (self.lbl_pasos, "ui.steps"),
                     (self.btn_aplicar, "ui.btnApply"), (self.btn_copia, "ui.btnBackup"), (self.btn_ultimo, "ui.btnUndoLast"),
                     (self.btn_todo, "ui.btnUndoAll"), (self.btn_play, "ui.btnPlay"), (self.chk_sim, "ui.chkSim"),
                     (self.lnk_carpeta, "ui.lnkFolder"), (self.lnk_compat, "ui.lnkCompat"), (self.lnk_manual, "ui.lnkManual")]:
            w.configure(text=self.t(k))
        for paso, (_fila, _chk, lbl) in zip(core.PASOS, self.filas_paso):
            lbl.configure(text=self.t(f"step.{paso['id']}.title"), anchor=lado, justify=just)
        self.lbl_desc.configure(justify=just, anchor="ne" if rtl else "nw")
        self._pintar_cabecera()
        self._seleccionar_paso(self.paso_sel)
        self._actualizar_estado()

    def _cambiar_idioma(self, codigo):
        if codigo == self.T.codigo:
            return
        self.T.usar(codigo)
        self.cfg["idioma"] = codigo
        core.guardar_config(self.cfg)
        self.aplicar_textos()
        if self.texto_bienvenida is not None and self._texto_log() == self.texto_bienvenida:
            self._limpiar_log()
            self._bienvenida()      # aún no se ha hecho nada: la bienvenida se reescribe en el idioma nuevo
        else:
            self._escribir_log("", "info")
            self._escribir_log(self.t("log.langChanged", core.IDIOMAS[codigo]), "title")

    # ------------------------------------------------------------------ pasos y apps
    def _seleccionar_paso(self, n):
        self.paso_sel = n
        for i, (fila, _chk, lbl) in enumerate(self.filas_paso):
            sel = i == n
            color = C["acento_claro"] if sel else C["tarjeta"]
            fila.configure(bg=color)
            lbl.configure(bg=color, fg=C["acento2"] if sel else C["texto"], font=self.f["negrita"] if sel else self.f["base"])
        paso = core.PASOS[n]
        texto = self.t(f"step.{paso['id']}.desc")
        if paso["paquetes"]:
            texto += "\n\n" + self.t("det.packages")
        self.lbl_desc.configure(text=texto)
        for w in self.marco_apps.winfo_children():
            w.destroy()
        self.vars_apps = {}
        if paso["paquetes"]:
            for pkg in paso["paquetes"]:
                var = tk.BooleanVar(value=self.nucleo.seleccion.get(pkg, True))
                var.trace_add("write", lambda *_a, p=pkg, v=var: self._marcar_app(p, v.get()))
                fila = tk.Frame(self.marco_apps, bg=C["tarjeta"])
                fila.pack(fill="x", padx=self.px(8), pady=self.px(2))
                ttk.Checkbutton(fila, variable=var, style="Tarjeta.TCheckbutton", text=self.t("pkg." + pkg)).pack(side="left")
                tk.Label(fila, text=pkg, bg=C["tarjeta"], fg=C["neutro"], font=self.f["peq"]).pack(side="left", padx=self.px(8))
                self.vars_apps[pkg] = var
        else:
            comandos = {"launcher": "am start -n <launcher>  →  cmd package set-home-activity <launcher>  →  pm disable-user --user 0 com.google.android.tvlauncher",
                        "dns": "settings put global private_dns_specifier dns.adguard-dns.com  →  settings put global private_dns_mode hostname",
                        "adid": "am start -a com.google.android.gms.settings.ADS_PRIVACY  " + self.t("det.adidOnly")}[paso["tipo"]]
            tk.Label(self.marco_apps, text=self.t("det.cmds") + "\n" + comandos, bg=C["tarjeta"], fg=C["suave"], font=self.f["mono"],
                     justify="left", anchor="nw", wraplength=self.px(560)).pack(fill="x", padx=self.px(10), pady=self.px(8))
        self.lienzo_apps.yview_moveto(0)

    def _marcar_app(self, pkg, marcada):
        self.nucleo.seleccion[pkg] = marcada

    def _rueda_apps(self, e):
        # Solo importa el sentido: en Windows delta va de 120 en 120 (o menos con touchpad), en macOS de 1 en 1,
        # y en Linux X11 llega como botón 4 (arriba) o 5 (abajo).
        arriba = e.num == 4 or (e.num != 5 and e.delta > 0)
        self.lienzo_apps.yview_scroll(-1 if arriba else 1, "units")

    # ------------------------------------------------------------------ registro
    def _escribir_log(self, texto, tipo):
        self.log.configure(state="normal")
        self.log.insert("end", texto + "\n", tipo)
        self.log.configure(state="disabled")
        self.log.see("end")

    def _texto_log(self):
        return self.log.get("1.0", "end")

    def _limpiar_log(self):
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")

    def _bienvenida(self):
        self._escribir_log(self._linea_autor(), "title")
        self._escribir_log("  " + self.t("start.forModel"), "info")
        self._escribir_log("", "info")
        self._escribir_log(self.t("start.before"), "title")
        for k in ("s0", "s1", "s2", "s3", "s4"):
            self._escribir_log("  " + self.t("start." + k), "info")
        self.texto_bienvenida = self._texto_log()

    def _linea_autor(self):
        return f"{self.t('app.name')} v{core.VERSION}  -  {self.t('sec.author')}: {core.AUTOR}"

    def _procesar_cola(self):
        try:
            while True:
                msg = self.cola.get_nowait()
                if msg[0] == "log":
                    self._escribir_log(msg[1], msg[2])
                elif msg[0] == "llamar":    # el hilo de trabajo necesita algo del hilo de la ventana (un diálogo)
                    _, func, evento, caja = msg
                    try:
                        caja.append(func())
                    finally:
                        evento.set()
                elif msg[0] == "fin":
                    self._fin_tarea(msg[1])
        except queue.Empty:
            pass
        self.root.after(50, self._procesar_cola)

    def en_ventana(self, func):
        """Desde el hilo de trabajo: ejecuta func en el hilo de la ventana y espera su resultado."""
        evento, caja = threading.Event(), []
        self.cola.put(("llamar", func, evento, caja))
        evento.wait()
        return caja[0] if caja else None

    # ------------------------------------------------------------------ tareas en segundo plano
    def tarea(self, func):
        if self.ocupado:
            return
        self.ocupado = True
        self._actualizar_estado()
        self.progreso.pack(side="top", fill="x", before=self.log)
        self.progreso.start(12)

        def trabajo():
            error = None
            try:
                func()
            # Cualquier fallo se muestra en el registro y la app sigue viva
            except Exception as e:  # noqa: BLE001  pylint: disable=broad-exception-caught
                error = str(e) or type(e).__name__
            self.cola.put(("fin", error))

        threading.Thread(target=trabajo, daemon=True).start()

    def _fin_tarea(self, error):
        self.ocupado = False
        self.progreso.stop()
        self.progreso.pack_forget()
        if error:
            self._escribir_log(self.t("log.error", error), "error")
        self._actualizar_estado()

    def _actualizar_estado(self):
        n = self.nucleo
        hay_adb = bool(n.adb)
        conectado = n.dispositivo is not None
        listo = conectado and self.aceptado and not self.ocupado
        self.lbl_adb.configure(text=self.t("ui.adbFound", n.adb) if hay_adb else self.t("ui.adbMissing"))
        if hay_adb:
            self.btn_adb.pack_forget()
        elif not self.btn_adb.winfo_ismapped():
            self.btn_adb.pack(side="right")
        self.lbl_vpn.configure(text=self.t("ui.vpn", ", ".join(self.vpn)) if self.vpn else "")
        textos = {"notAuth": ("ui.notAuth", C["aviso"]), "noConn": ("ui.noConn", C["error"]), "connected": (None, C["ok"])}
        clave, color = textos.get(self.estado, ("ui.notConnected", C["neutro"]))
        if self.estado == "connected":
            d = n.dispositivo
            texto = self.t("ui.connected", d["fabricante"], d["modelo"], d["interno"], d["android"], d["serie"])
        else:
            texto = self.t(clave)
        self.lbl_estado.configure(text=texto)
        self.punto.delete("all")
        self.punto.create_oval(1, 1, self.px(11), self.px(11), fill=color, outline=color)
        estado = "!disabled" if hay_adb and not self.ocupado else "disabled"
        for b in (self.btn_buscar, self.btn_conectar):
            b.state([estado])
        for b in (self.btn_aplicar, self.btn_copia, self.btn_play):
            b.state(["!disabled" if listo else "disabled"])
        pend = len(n.pendientes()) if conectado else 0
        for b in (self.btn_ultimo, self.btn_todo):
            b.state(["!disabled" if listo and pend else "disabled"])
        self.lbl_pend.configure(text=self.t("ui.pending", pend) if conectado else "")
        self.cmb_idioma.state(["disabled" if self.ocupado else "!disabled", "readonly"])

    # ------------------------------------------------------------------ acciones
    def _simulacion(self):
        self.nucleo.simulacion = self.var_sim.get()
        self._escribir_log(self.t("log.simOn") if self.nucleo.simulacion else self.t("log.simOff"), "warn")

    def _descargar_adb(self):
        if messagebox.askyesno(self.t("dlg.adbTitle"), self.t("dlg.adbAsk", core.LOCAL_ROOT), parent=self.root):
            def hacer():
                ruta = self.nucleo.instalar_adb()
                if ruta:
                    self.nucleo.item(self.t("log.adbReady", ruta), "ok")
            self.tarea(hacer)

    def _buscar(self):
        def hacer():
            ips = self.nucleo.buscar_tv_en_red()
            def mostrar():
                self.cmb_ips.configure(values=ips)
                if ips:
                    self.cmb_ips.current(0)
                    self.var_ip.set(ips[0])
            self.en_ventana(mostrar)
            self.nucleo.item(self.t("log.found", ", ".join(ips)) if ips else self.t("log.notFound"), "ok" if ips else "warn")
        self.tarea(hacer)

    def _conectar(self):
        ip = self.var_ip.get().strip()
        try:
            ipaddress.IPv4Address(ip)
        except ValueError:
            messagebox.showinfo(self.t("dlg.notice"), self.t("dlg.badIp"), parent=self.root)
            return
        self.estado, self.aceptado = "none", False

        def hacer():
            n = self.nucleo
            self.vpn = n.vpn_activas()
            n.log("", "info")
            n.log(self.t("log.connTitle"), "title")
            r = n.conectar(ip)
            if r != "ok":
                self.estado = "notAuth" if r == "no_autorizado" else "noConn"
                n.item(self.t("log.notAuth") if r == "no_autorizado" else self.t("log.noConn"), "warn" if r == "no_autorizado" else "error")
                return
            self.cfg["ultimaIp"] = ip
            core.guardar_config(self.cfg)
            d = n.info_dispositivo()
            self.estado = "connected"
            n.item(self.t("ui.connected", d["fabricante"], d["modelo"], d["interno"], d["android"], d["serie"]), "ok")
            if d["compatible"]:
                self.aceptado = True
                n.item(self.t("log.compatOk"), "ok")
            else:
                for m in d["motivos"]:
                    n.item(self.t("log.warnPrefix", m), "warn")
                self.aceptado = self.en_ventana(lambda: messagebox.askyesno(
                    self.t("dlg.incompatTitle"), self.t("dlg.incompat", "\n".join(d["motivos"])), icon="warning", parent=self.root))
                n.item(self.t("log.unverified") if self.aceptado else self.t("log.blocked"), "warn")
            pend = len(n.pendientes())
            if pend:
                n.item(self.t("log.pendingInfo", pend), "info")
        self.tarea(hacer)

    def _copia(self):
        def hacer():
            self.nucleo.log("", "info")
            self.nucleo.copia_seguridad()
            self.copia_hecha = True
        self.tarea(hacer)

    def _play_store(self):
        self.tarea(lambda: self.nucleo.escribir_tv(self.t("exp.playStore"),
                                                   "am start -a android.intent.action.VIEW -d market://details?id=com.spocky.projengmenu"))

    def _aplicar(self):
        sel = [p for p, v in zip(core.PASOS, self.var_pasos) if v.get()]
        if not sel:
            messagebox.showinfo(self.t("dlg.notice"), self.t("dlg.noneChecked"), parent=self.root)
            return
        modo = self.t("dlg.modeSim") if self.nucleo.simulacion else self.t("dlg.modeReal")
        lista = "\n".join("  - " + self.t(f"step.{p['id']}.title") for p in sel)
        if not messagebox.askyesno(self.t("dlg.applyTitle"), self.t("dlg.apply", modo, lista), parent=self.root):
            return

        def hacer():
            n = self.nucleo
            if not self.copia_hecha:
                n.log("", "info")
                n.copia_seguridad()
                self.copia_hecha = True
            for paso in sel:
                r = n.aplicar_paso(paso)
                if r == "manual":
                    self.en_ventana(lambda: messagebox.showinfo(self.t("dlg.adidTitle"), self.t("dlg.adid"), parent=self.root))
                    n.escribir_tv(self.t("exp.homeExit"), "input keyevent KEYCODE_HOME")
                    continue
                if not r:
                    n.item(self.t("log.stopped", self.t(f"step.{paso['id']}.title")), "error")
                    return
            n.log("", "info")
            n.log(self.t("log.finished"), "title")
            if not n.simulacion:
                n.explicar(self.t("exp.foreground"))
                n.item(self.t("log.foreground", n.app_primer_plano()), "out")
            n.item(self.t("log.allDone"), "ok")
        self.tarea(hacer)

    def _deshacer(self, deshacer, clave_ok):
        """Lanza deshacer_ultimo / deshacer_todo y, si todo salió bien, lo dice en el registro."""
        def hacer():
            if deshacer():
                self.nucleo.item(self.t(clave_ok), "ok")
        self.tarea(hacer)

    def _deshacer_ultimo(self):
        entradas = self.nucleo.ultimo_lote()
        if entradas and messagebox.askyesno(self.t("dlg.undoLastTitle"), self.t("dlg.undoLast", len(entradas),
                                            self.t(f"step.{entradas[0].get('paso')}.title")), parent=self.root):
            self._deshacer(self.nucleo.deshacer_ultimo, "log.undone")

    def _deshacer_todo(self):
        num = len(self.nucleo.pendientes())
        if num and messagebox.askyesno(self.t("dlg.undoAllTitle"), self.t("dlg.undoAll", num), parent=self.root):
            self._deshacer(self.nucleo.deshacer_todo, "log.allUndone")

    def _abrir(self, ruta):
        if not core.abrir_con_sistema(ruta):
            self._escribir_log(self.t("log.error", ruta), "error")

    def _abrir_carpeta(self):
        ruta = self.nucleo.dispositivo["carpeta"] if self.nucleo.dispositivo else core.DATA_ROOT
        os.makedirs(ruta, exist_ok=True)
        self._abrir(ruta)

    def _abrir_manual(self):
        for codigo in (self.T.codigo, "en"):
            ruta = os.path.join(core.BASE, f"README_{codigo}.txt")
            if os.path.exists(ruta):
                self._abrir(ruta)
                return

    # ------------------------------------------------------------------ aviso de seguridad
    def aviso_seguridad(self, solo_info=False):
        """Ventana con selector de idioma; al cambiarlo, el aviso se vuelve a escribir en ese idioma."""
        dlg = tk.Toplevel(self.root)
        dlg.configure(bg=C["tarjeta"])
        dlg.transient(self.root)
        dlg.resizable(False, False)
        if self.img_icono:
            dlg.iconphoto(False, self.img_icono)
        resultado = {"ok": False}

        franja = tk.Canvas(dlg, height=self.px(6), highlightthickness=0, bd=0, bg=C["aviso"])
        franja.pack(fill="x")
        cab = tk.Frame(dlg, bg=C["tarjeta"], padx=self.px(20), pady=self.px(14))
        cab.pack(fill="x")
        icono = tk.Canvas(cab, width=self.px(40), height=self.px(40), bg=C["tarjeta"], highlightthickness=0)
        icono.create_oval(2, 2, self.px(38), self.px(38), fill="#fef3c7", outline="")
        icono.create_text(self.px(20), self.px(20), text="!", fill=C["aviso"], font=(self.f["cabecera"][0], 18, "bold"))
        icono.pack(side="left")
        lbl_tit = tk.Label(cab, bg=C["tarjeta"], fg=C["texto"], font=self.f["titulo_tarjeta"])
        lbl_tit.pack(side="left", padx=self.px(12))
        cmb = None
        if not solo_info:
            cmb = ttk.Combobox(cab, state="readonly", width=12, values=list(core.IDIOMAS.values()))
            cmb.pack(side="right")
            lbl_elige = tk.Label(cab, bg=C["tarjeta"], fg=C["suave"], font=self.f["negrita"])
            lbl_elige.pack(side="right", padx=self.px(8))
        cuerpo = tk.Frame(dlg, bg=C["tarjeta"], padx=self.px(20))
        cuerpo.pack(fill="both", expand=True)
        txt = tk.Text(cuerpo, width=74, height=24, wrap="word", relief="flat", bg=C["tarjeta"], fg=C["texto"],
                      font=self.f["base"], highlightthickness=0, bd=0, spacing1=1, spacing3=3)
        barra = ttk.Scrollbar(cuerpo, orient="vertical", command=txt.yview)
        txt.configure(yscrollcommand=barra.set)
        txt.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        txt.tag_configure("cab", font=self.f["negrita"], foreground=C["acento2"])
        pie = tk.Frame(dlg, bg=C["fondo"], padx=self.px(20), pady=self.px(12))
        pie.pack(fill="x")
        b_no = ttk.Button(pie, command=dlg.destroy)
        b_ok = ttk.Button(pie, style="Acento.TButton")

        def aceptar():
            resultado["ok"] = True
            dlg.destroy()
        b_ok.configure(command=aceptar)
        if solo_info:
            b_ok.configure(command=dlg.destroy)
            b_ok.pack(side="right")
        else:
            b_no.pack(side="right")
            b_ok.pack(side="right", padx=(0, self.px(8)))

        def rellenar():
            rtl = self.T.rtl
            dlg.title(self.t("compat.title") if solo_info else self.t("sec.title"))
            lbl_tit.configure(text=self.t("compat.title") if solo_info else self.t("sec.head"))
            if cmb:
                cmb.current(list(core.IDIOMAS).index(self.T.codigo))
                lbl_elige.configure(text=self.t("sec.chooseLang"))
            b_ok.configure(text=self.t("btn.close") if solo_info else self.t("btn.accept"))
            b_no.configure(text=self.t("btn.cancel"))
            partes = [self.t("sec.intro"), self.t("compat.text"), self.t("sec.risk"), self._linea_autor()]
            if not solo_info:
                partes.append(self.t("sec.question"))
            txt.configure(state="normal")
            txt.delete("1.0", "end")
            for bloque in "\n\n".join(partes).split("\n"):
                es_cab = bloque.isupper() or (bloque.endswith(":") and bloque.upper() == bloque)
                txt.insert("end", bloque + "\n", ("cab",) if es_cab else ())
            txt.tag_add("dir", "1.0", "end")
            txt.tag_configure("dir", justify="right" if rtl else "left")
            txt.configure(state="disabled")

        if cmb:
            def cambiar(_e):
                codigo = list(core.IDIOMAS)[cmb.current()]
                if codigo != self.T.codigo:
                    self.T.usar(codigo)
                    rellenar()
            cmb.bind("<<ComboboxSelected>>", cambiar)
        rellenar()
        dlg.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - dlg.winfo_reqwidth()) // 2
        y = self.root.winfo_rooty() + max(0, (self.root.winfo_height() - dlg.winfo_reqheight()) // 2)
        dlg.geometry(f"+{max(0, x)}+{max(0, y)}")
        b_ok.focus_set()
        dlg.grab_set()
        self.root.wait_window(dlg)
        return resultado["ok"] or solo_info

    # ------------------------------------------------------------------ arranque
    def ejecutar(self):
        self.nucleo.buscar_adb()
        self.aplicar_textos()
        self.root.deiconify()
        self.root.update_idletasks()
        idioma_antes = self.T.codigo
        if not self.aviso_seguridad():
            self.root.destroy()
            return
        if self.T.codigo != idioma_antes:   # idioma elegido en el aviso: se aplica a toda la app y se recuerda
            self.cfg["idioma"] = self.T.codigo
            core.guardar_config(self.cfg)
            self.aplicar_textos()
        self._bienvenida()

        def vpn():
            self.vpn = self.nucleo.vpn_activas()
            self.en_ventana(self._actualizar_estado)
        threading.Thread(target=vpn, daemon=True).start()
        self.root.mainloop()


def main():
    parser = argparse.ArgumentParser(description=f"{core.PRODUCTO} v{core.VERSION} - {core.AUTOR}")
    parser.add_argument("--lang", choices=list(core.IDIOMAS), help="idioma de la interfaz")
    args, _ = parser.parse_known_args()   # se ignoran argumentos ajenos (p. ej. -psn_... del Finder de macOS)
    if tk.TkVersion < TK_MINIMO:
        raiz = tk.Tk()
        raiz.withdraw()
        messagebox.showerror(core.PRODUCTO, f"Tk {tk.TkVersion} < {TK_MINIMO}.\n\nInstall Python from https://www.python.org/downloads/ "
                                            "(includes a recent Tk) / Instala Python desde python.org.")
        raiz.destroy()
        sys.exit(1)
    App(args.lang).ejecutar()


if __name__ == "__main__":
    main()
