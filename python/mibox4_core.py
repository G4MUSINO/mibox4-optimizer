"""MiBOX4 Optimizer - núcleo multiplataforma (Windows, macOS y Linux).

Lógica para optimizar la Xiaomi Mi Box S / "Mi Box 4" (MIBOX4, Android TV 9) por adb: receta de pasos,
paquetes protegidos, conexión, copia de seguridad, diario para deshacer y textos en 11 idiomas.
No tiene interfaz: la ventana (MiBOX4Optimizer.py) le pasa una función de registro.

Comparte formato con la versión de Windows (PowerShell): los mismos lang/*.json, el mismo diario.json
y el mismo config.json, en la misma carpeta de datos. Requiere Python 3.8 o superior, sin librerías extra.

Autor:   GAMUSINO
Versión: 1.5
"""

import contextlib
import csv
import datetime
import io
import ipaddress
import itertools
import json
import locale
import os
import platform
import random
import re
import shutil
import socket
import stat
import subprocess
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

VERSION = "1.5"
AUTOR = "GAMUSINO"
PRODUCTO = "MiBOX4 Optimizer"
SIMULADO = "__SIMULADO__"   # lo devuelve escribir_tv() en modo simulación en lugar de la salida de adb

SISTEMA = platform.system()          # 'Windows', 'Darwin' (macOS) o 'Linux'
SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)   # Windows: sin consolas emergentes; en el resto, 0
PREFIJO_PKG = "package:"
BASE = os.path.dirname(os.path.abspath(__file__))
LANG_DIR = os.path.join(BASE, "lang")

# ------------------------------------------------------------------ Idiomas
IDIOMAS = {
    "es": "Español", "en": "English", "de": "Deutsch", "fr": "Français", "it": "Italiano", "pt": "Português",
    "ro": "Română", "pl": "Polski", "tr": "Türkçe", "ru": "Русский", "ar": "العربية",
}
IDIOMAS_RTL = {"ar"}


def _leer_idioma(codigo):
    ruta = os.path.join(LANG_DIR, codigo + ".json")
    if not os.path.exists(ruta):
        return {}
    with open(ruta, encoding="utf-8-sig") as f:
        return json.load(f)


class Textos:
    """Textos traducidos: t('clave', valor1, valor2...) sustituye {0}, {1}... Si falta, inglés; si no, la clave."""

    def __init__(self, codigo="es"):
        self.respaldo = _leer_idioma("en")
        self.codigo = "en"
        self.txt = {}
        self.usar(codigo)

    def usar(self, codigo):
        if codigo not in IDIOMAS:
            codigo = "en"
        self.codigo = codigo
        self.txt = _leer_idioma(codigo)

    @property
    def rtl(self):
        return self.codigo in IDIOMAS_RTL

    def t(self, clave, *valores):
        s = self.txt.get(clave) or self.respaldo.get(clave) or clave
        return s.format(*valores) if valores else s


def _idioma_crudo():
    """Código de idioma del sistema tal cual (p. ej. 'es_ES', 'en-GB'), o '' si no se puede leer."""
    if SISTEMA == "Windows":   # idioma de la interfaz de Windows (getlocale devuelve 'Spanish_Spain')
        try:
            import ctypes  # noqa: PLC0415  pylint: disable=import-outside-toplevel
            return locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage(), "")
        except (AttributeError, OSError):
            pass
    if SISTEMA == "Darwin":    # abierta desde el Finder no hay LANG: se pregunta a macOS
        try:
            r = subprocess.run(["defaults", "read", "-g", "AppleLanguages"],  # noqa: S607 (herramienta del sistema)
                               capture_output=True, text=True, timeout=5, check=False)
            m = re.search(r"[a-z]{2}", r.stdout)
            if m:
                return m.group(0)
        except (OSError, subprocess.SubprocessError):
            pass
    try:
        return locale.getlocale()[0] or os.environ.get("LANG") or ""
    except ValueError:
        return os.environ.get("LANG") or ""


def idioma_sistema():
    loc = _idioma_crudo()[:2].lower()
    return loc if loc in IDIOMAS else "en"


# ------------------------------------------------------------------ Carpetas (iguales que la versión de Windows)
def _documentos_windows():
    """Carpeta Documentos real (respeta la redirección a OneDrive), como [Environment]::GetFolderPath('MyDocuments')."""
    # pylint: disable=import-outside-toplevel
    import ctypes  # noqa: PLC0415  (solo se usa en Windows)
    import uuid  # noqa: PLC0415
    from ctypes import wintypes  # noqa: PLC0415

    class GUID(ctypes.Structure):
        _fields_ = [("Data1", wintypes.DWORD), ("Data2", wintypes.WORD), ("Data3", wintypes.WORD), ("Data4", ctypes.c_ubyte * 8)]

    u = uuid.UUID("{FDD39AD0-238F-46AF-ADB4-6C85480369C7}")   # FOLDERID_Documents
    g = GUID(u.time_low, u.time_mid, u.time_hi_version)
    for i, b in enumerate(u.bytes[8:]):
        g.Data4[i] = b
    ruta = ctypes.c_wchar_p()
    if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(g), 0, None, ctypes.byref(ruta)) != 0:
        return os.path.join(os.path.expanduser("~"), "Documents")
    valor = ruta.value
    ctypes.windll.ole32.CoTaskMemFree(ruta)
    return valor


def carpeta_documentos():
    casa = os.path.expanduser("~")
    if SISTEMA == "Windows":
        return _documentos_windows()
    if SISTEMA == "Linux" and shutil.which("xdg-user-dir"):
        try:
            r = subprocess.run(["xdg-user-dir", "DOCUMENTS"],  # noqa: S607 (herramienta del sistema)
                               capture_output=True, text=True, timeout=5, check=False)
            if r.stdout.strip() and os.path.isdir(r.stdout.strip()):
                return r.stdout.strip()
        except (OSError, subprocess.SubprocessError):
            pass
    docs = os.path.join(casa, "Documents")
    return docs if os.path.isdir(docs) else casa


def carpeta_local():
    """Datos de programa: adb descargado. Windows %LOCALAPPDATA%, macOS Application Support, Linux ~/.local/share."""
    if SISTEMA == "Windows":
        return os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), PRODUCTO)
    if SISTEMA == "Darwin":
        return os.path.join(os.path.expanduser("~/Library/Application Support"), PRODUCTO)
    return os.path.join(os.environ.get("XDG_DATA_HOME", os.path.expanduser("~/.local/share")), "mibox4-optimizer")


DATA_ROOT = os.path.join(carpeta_documentos(), PRODUCTO)
LOCAL_ROOT = carpeta_local()
CONFIG = os.path.join(DATA_ROOT, "config.json")


def leer_config():
    try:
        with open(CONFIG, encoding="utf-8-sig") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def guardar_json(ruta, datos, sangria=2):
    """Escritura atómica: se escribe en un temporal y se sustituye de golpe. Si el programa se cierra o falla
    a mitad, el archivo anterior queda intacto (importante para diario.json, que es lo que permite deshacer)."""
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    temporal = ruta + ".tmp"
    with open(temporal, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=sangria)
    os.replace(temporal, ruta)


def guardar_config(datos):
    with contextlib.suppress(OSError):   # no es crítico: solo recuerda la última IP y el idioma
        guardar_json(CONFIG, datos, sangria=4)


def abrir_con_sistema(ruta):
    """Abre un archivo o carpeta con la aplicación predeterminada del sistema. Devuelve False si no se pudo."""
    try:
        if SISTEMA == "Windows":
            os.startfile(ruta)   # noqa: S606 (ruta propia)
        else:   # se lanza y se olvida: el visor sigue abierto aunque se cierre la app
            # pylint: disable-next=consider-using-with
            subprocess.Popen(["open" if SISTEMA == "Darwin" else "xdg-open", ruta],  # noqa: S603
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return True
    except OSError:
        return False


# ------------------------------------------------------------------ Receta
# Dispositivo para el que está hecha y probada la receta:
#   Xiaomi Mi Box S (MDZ-22-AB / MDZ-22-AG), vendida en algunos mercados como "Mi Box 4".
#   En el sistema: ro.product.model = MIBOX4, ro.product.device = oneday, Android TV 9.
MODELO_ESPERADO = "MIBOX4"
DEVICE_ESPERADO = "oneday"
ANDROID_ESPERADO = "9"
TVLAUNCHER = "com.google.android.tvlauncher"
LAUNCHERS_ALTERNATIVOS = [("com.spocky.projengmenu", "Projectivity Launcher"), ("me.efesser.flauncher", "FLauncher")]
DNS_SERVIDOR = "dns.adguard-dns.com"
# Lo que responde AdGuard a un dominio bloqueado (no es una dirección de escucha)
RESPUESTAS_BLOQUEO = ("0.0.0.0", "127.0.0.1")  # noqa: S104  # nosec B104
CMD_HOME = "cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME"

# Paquetes que la app nunca deshabilita (pantalla negra / mando muerto si se tocan).
PROTEGIDOS = {
    "android", "com.android.systemui", "com.android.tv.settings", "com.android.providers.settings",
    "com.android.providers.tv", "mitv.service", "com.google.android.tv",
    "com.droidlogic", "com.droidlogic.overlay", "com.droidlogic.ble",
    "com.android.bluetooth", "com.android.inputdevices", "com.google.android.tv.remote.service",
    "com.android.companiondevicemanager", "com.google.android.tungsten.setupwraith",
    "com.google.android.packageinstaller", "com.android.defcontainer", "com.android.vending",
    "com.google.android.gms", "com.google.android.gsf", "com.google.android.webview",
    "com.google.android.inputmethod.latin", "com.xiaomi.mitv.updateservice", "com.xiaomi.mitv.res",
    "com.google.android.tvlauncher",   # solo el paso "launcher" lo desactiva, tras verificar el sustituto
}

# Títulos y descripciones: claves step.<id>.title / .desc y pkg.<paquete> en lang/*.json.
# Cada app de un paso tiene su casilla; vienen marcadas todas salvo las de "desmarcados".
# Mi TV+ y Pluto TV vienen desmarcados: son canales gratuitos que se conservan salvo que el usuario los marque.
PASOS = [
    {"id": "anuncios", "tipo": "deshabilitar", "marcado": True, "paquetes": [
        "com.google.android.tvrecommendations", "com.mitv.tvhome.atv", "com.mitv.tvhome.michannel",
        "com.xm.webcontent", "android.autoinstalls.config.xiaomi.mibox3", "android.autoinstalls.config.xioami.mibox3",
        "com.mitv.tvhome.mitvplus", "tv.pluto.android"],
     "desmarcados": ["com.mitv.tvhome.mitvplus", "tv.pluto.android"]},
    {"id": "rastreo", "tipo": "deshabilitar", "marcado": True, "paquetes": [
        "com.miui.tv.analytics", "tv.alphonso.alphonso_eula", "com.google.android.feedback",
        "com.google.android.tv.bugreportsender"]},
    {"id": "preinstaladas", "tipo": "deshabilitar", "marcado": True, "paquetes": [
        "com.google.android.videos", "com.google.android.play.games", "com.google.android.youtube.tvmusic",
        "com.mitv.videoplayer", "com.android.camera2", "com.android.printspooler",
        "com.google.android.backdrop", "com.mitv.milinkservice", "com.google.android.marvin.talkback"]},
    {"id": "opcionales", "tipo": "deshabilitar", "marcado": False, "paquetes": [
        "com.google.android.apps.mediashell", "com.google.android.katniss", "com.google.android.speech.pumpkin"]},
    {"id": "launcher", "tipo": "launcher", "marcado": True, "paquetes": []},
    {"id": "dns", "tipo": "dns", "marcado": True, "paquetes": []},
    {"id": "adid", "tipo": "adid", "marcado": True, "paquetes": []},
]


def seleccion_inicial():
    """Paquete -> True (se deshabilita) / False (se conserva)."""
    sel = {}
    for paso in PASOS:
        for pkg in paso["paquetes"]:
            sel[pkg] = pkg not in paso.get("desmarcados", [])
    return sel


def valor_seguro(valor):
    """Solo letras, números y . _ - / : -> evita que un diario.json manipulado inyecte órdenes en la TV."""
    return bool(valor) and re.fullmatch(r"[\w.\-/:]+", str(valor)) is not None


def lista_paquetes(salida):
    """Nombres de 'pm list packages' (líneas 'package:<nombre>' o, con -f, 'package:<ruta>=<nombre>')."""
    return [linea[len(PREFIJO_PKG):].strip() for linea in salida.splitlines() if linea.startswith(PREFIJO_PKG)]


def componentes(salida):
    """Líneas con forma de componente Android 'paquete/actividad'."""
    return [linea.strip() for linea in salida.splitlines() if re.fullmatch(r"\S+/\S+", linea.strip())]


# ------------------------------------------------------------------ Núcleo
class Nucleo:
    """Estado y operaciones. `registro(texto, tipo)` muestra cada línea (tipos: explain, cmd, out, ok, warn,
    error, dim, title, info). Los métodos que hablan con la TV bloquean: la interfaz los llama en un hilo."""

    def __init__(self, textos, registro=None):
        self.T = textos
        self.registro = registro or (lambda texto, tipo: print(f"[{tipo}] {texto}"))
        self.adb = None
        self.destino = None        # "ip:puerto"
        self.dispositivo = None    # dict con modelo, android, serie, carpeta...
        self.simulacion = False
        self.seleccion = seleccion_inicial()
        self._servidor_listo = False
        self._lotes = itertools.count(random.randrange(1000))  # noqa: S311  sufijo de lote: no se repite en la sesión
        self._migrar_datos_antiguos()

    # --- registro
    def log(self, texto, tipo="info"):
        self.registro(texto, tipo)

    def explicar(self, texto):
        self.log("# " + texto, "explain")

    def item(self, texto, tipo="info"):
        self.log("  " + texto, tipo)

    def t(self, clave, *valores):
        return self.T.t(clave, *valores)

    @staticmethod
    def _migrar_datos_antiguos():
        # Hasta la versión 1.4 (Windows) la carpeta se llamaba "MiBoxLimpieza": se copia una vez (la antigua se conserva).
        antigua = os.path.join(os.path.dirname(DATA_ROOT), "MiBoxLimpieza")
        if os.path.isdir(antigua) and not os.path.exists(DATA_ROOT):
            with contextlib.suppress(OSError):   # sin migración la app funciona igual (solo no verá el diario antiguo)
                shutil.copytree(antigua, DATA_ROOT)

    # --- adb
    def buscar_adb(self):
        exe = "adb.exe" if SISTEMA == "Windows" else "adb"
        candidatos = [shutil.which("adb"), os.path.join(LOCAL_ROOT, "platform-tools", exe)]
        if SISTEMA == "Windows":
            local = os.environ.get("LOCALAPPDATA", "")
            candidatos.append(os.path.join(local, "MiBoxLimpieza", "platform-tools", exe))
            candidatos.append(os.path.join(local, "Android", "Sdk", "platform-tools", exe))
            winget = os.path.join(local, "Microsoft", "WinGet", "Packages")
            if os.path.isdir(winget):
                candidatos += [os.path.join(winget, d, "platform-tools", exe) for d in os.listdir(winget) if d.startswith("Google.PlatformTools")]
            candidatos.append(r"C:\platform-tools\adb.exe")
        elif SISTEMA == "Darwin":
            candidatos += [os.path.expanduser("~/Library/Android/sdk/platform-tools/adb"), "/opt/homebrew/bin/adb", "/usr/local/bin/adb"]
        else:
            candidatos += [os.path.expanduser("~/Android/Sdk/platform-tools/adb"), "/usr/bin/adb", "/usr/local/bin/adb"]
        for c in candidatos:
            if c and os.path.isfile(c):
                self.adb = c
                return c
        return None

    def instalar_adb(self):
        nombre = {"Windows": "windows", "Darwin": "darwin"}.get(SISTEMA, "linux")
        url = f"https://dl.google.com/android/repository/platform-tools-latest-{nombre}.zip"
        os.makedirs(LOCAL_ROOT, exist_ok=True)
        self.explicar(self.t("exp.download", LOCAL_ROOT))
        try:
            with urllib.request.urlopen(url, timeout=120) as r:   # nosec B310 (URL https fija de Google)
                datos = r.read()
        except OSError as e:
            raise RuntimeError(self.t("err.download", e)) from e
        self.explicar(self.t("exp.unzip"))
        with zipfile.ZipFile(io.BytesIO(datos)) as z:
            z.extractall(LOCAL_ROOT)
        if SISTEMA != "Windows":   # zipfile no conserva el permiso de ejecución
            carpeta = os.path.join(LOCAL_ROOT, "platform-tools")
            for f in os.listdir(carpeta):
                ruta = os.path.join(carpeta, f)
                if os.path.isfile(ruta):   # adb y fastboot: ejecutables, como en el zip original
                    os.chmod(ruta, os.stat(ruta).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)  # noqa: S103
        return self.buscar_adb()

    def _iniciar_servidor(self):
        # El servidor adb se arranca aparte y SIN capturar su salida. Si lo arrancase por sí solo un comando con la
        # salida capturada, el servidor heredaría esos canales y la app esperaría su final para siempre.
        if self._servidor_listo:
            return
        with contextlib.suppress(subprocess.TimeoutExpired):
            subprocess.run([self.adb, "start-server"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,  # noqa: S603
                           stderr=subprocess.DEVNULL, timeout=20, creationflags=SIN_VENTANA, check=False)
        self._servidor_listo = True

    def adb_cmd(self, argumentos, timeout=60, sin_destino=False, binario=False):
        if not self.adb:
            raise RuntimeError(self.t("err.noAdb"))
        self._iniciar_servidor()
        cmd = [self.adb]
        if not sin_destino and self.destino:
            cmd += ["-s", self.destino]
        cmd += argumentos
        try:
            r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout,  # noqa: S603 (lista, sin shell)
                               creationflags=SIN_VENTANA, check=False)
        except subprocess.TimeoutExpired as e:
            return (e.stdout or b"") if binario else (e.stdout or b"").decode("utf-8", "replace").strip()
        if binario:
            return r.stdout
        return (r.stdout + r.stderr).decode("utf-8", "replace").strip()

    def shell(self, comando, timeout=60):
        return self.adb_cmd(["shell", comando], timeout=timeout)

    def leer_tv(self, explicacion, comando, silencioso=False):
        """Lectura: explica, ejecuta y devuelve la salida (no cambia nada en la TV)."""
        if not silencioso:
            self.explicar(explicacion)
            self.log("> adb shell " + comando, "cmd")
        return self.shell(comando)

    def escribir_tv(self, explicacion, comando):
        """Escritura: explica, ejecuta (o simula) y muestra la salida."""
        self.explicar(explicacion)
        self.log("> adb shell " + comando, "cmd")
        if self.simulacion:
            self.item(self.t("log.sim"), "dim")
            return SIMULADO
        salida = self.shell(comando)
        if salida:
            self.item(salida, "out")
        return salida

    # --- red y conexión
    @staticmethod
    def vpn_activas():
        """Nombres de adaptadores VPN activos (Windows y Linux; en macOS no es fiable y se omite)."""
        patron = re.compile(r"VPN|TAP-|WireGuard|Wintun|Proton|Nord|Express|OpenVPN|Surfshark|Mullvad|^tun\d|^wg\d|^nordlynx", re.I)
        if SISTEMA == "Windows":
            try:
                r = subprocess.run(["powershell.exe", "-NoProfile", "-Command",  # noqa: S607
                                    "Get-NetAdapter | Where-Object Status -eq 'Up' | ForEach-Object { $_.Name + '|' + $_.InterfaceDescription }"],
                                   capture_output=True, text=True, timeout=20, creationflags=SIN_VENTANA, check=False)
                return [linea.split("|")[0] for linea in r.stdout.splitlines() if patron.search(linea)]
            except (OSError, subprocess.SubprocessError):
                return []
        if SISTEMA == "Linux":
            try:
                return [n for _, n in socket.if_nameindex() if patron.search(n)]
            except OSError:
                return []
        return []

    @staticmethod
    def ips_locales():
        ips = set()
        try:   # IP principal: abrir un socket UDP no envía nada, solo elige la interfaz de salida
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("192.0.2.1", 9))
                ips.add(s.getsockname()[0])
        except OSError:
            pass
        try:
            for ip in socket.gethostbyname_ex(socket.gethostname())[2]:
                ips.add(ip)
        except OSError:
            pass
        return [ip for ip in ips if not ip.startswith(("127.", "169.254.")) and ipaddress.ip_address(ip).is_private]

    def buscar_tv_en_red(self, puerto=5555):
        """Equipos con el puerto 5555 (adb) abierto en la red /24 del ordenador."""
        def probar(host):
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1.0)
                return host if s.connect_ex((host, puerto)) == 0 else None

        encontrados = set()
        with ThreadPoolExecutor(max_workers=64) as ex:
            for ip in self.ips_locales():
                base = ip.rsplit(".", 1)[0]
                self.explicar(self.t("exp.scan", puerto, base))
                hosts = [h for h in (f"{base}.{i}" for i in range(1, 255)) if h != ip]
                encontrados.update(h for h in ex.map(probar, hosts) if h)
        return sorted(encontrados, key=ipaddress.IPv4Address)

    def conectar(self, ip, puerto=5555):
        self.destino = f"{ip.strip()}:{puerto}"
        self.dispositivo = None
        self.explicar(self.t("exp.connect"))
        self.log("> adb connect " + self.destino, "cmd")
        salida = self.adb_cmd(["connect", self.destino], sin_destino=True, timeout=20)
        self.item(salida, "out")
        estado = self.adb_cmd(["get-state"], timeout=10)
        if "offline" in estado:
            self.explicar(self.t("exp.offline"))
            self.log("> adb kill-server  /  adb connect", "cmd")
            self.adb_cmd(["kill-server"], sin_destino=True, timeout=15)
            self._servidor_listo = False   # el siguiente comando lo volverá a arrancar sin capturar su salida
            time.sleep(1)
            salida = self.adb_cmd(["connect", self.destino], sin_destino=True, timeout=20)
            self.item(salida, "out")
            time.sleep(2)
            estado = self.adb_cmd(["get-state"], timeout=10)
        if "unauthorized" in estado or "authenticate" in salida:
            return "no_autorizado"
        return "ok" if estado.strip() == "device" else "sin_conexion"

    def info_dispositivo(self):
        modelo = self.leer_tv(self.t("exp.model"), "getprop ro.product.model")
        android = self.leer_tv(self.t("exp.android"), "getprop ro.build.version.release")
        interno = self.leer_tv(self.t("exp.internal"), "getprop ro.product.device")
        fab = self.leer_tv(self.t("exp.maker"), "getprop ro.product.manufacturer", silencioso=True)
        serie = self.leer_tv(self.t("exp.serial"), "getprop ro.serialno", silencioso=True) or re.sub(r"[:.]", "_", self.destino)
        motivos = []
        if modelo != MODELO_ESPERADO:
            motivos.append(self.t("why.model", modelo, MODELO_ESPERADO))
        if interno != DEVICE_ESPERADO:
            motivos.append(self.t("why.internal", interno, DEVICE_ESPERADO))
        if android != ANDROID_ESPERADO:
            motivos.append(self.t("why.android8", android) if android.startswith("8") else self.t("why.android", android, ANDROID_ESPERADO))
        carpeta = os.path.join(DATA_ROOT, re.sub(r"[^\w-]", "", modelo) + "_" + re.sub(r"[^\w-]", "_", serie))
        os.makedirs(carpeta, exist_ok=True)
        self.dispositivo = {"modelo": modelo, "interno": interno, "android": android, "fabricante": fab, "serie": serie,
                            "compatible": not motivos, "motivos": motivos, "carpeta": carpeta}
        return self.dispositivo

    # --- consultas a la TV
    def paquetes(self, opciones=""):
        return lista_paquetes(self.shell("pm list packages " + opciones))

    def home_actual(self):
        lineas = componentes(self.shell(CMD_HOME))
        return lineas[-1] if lineas else ""

    def launchers_disponibles(self):
        return componentes(self.shell(CMD_HOME.replace("resolve-activity", "query-activities")))

    def app_primer_plano(self):
        m = re.search(r"u0 (\S+)/", self.shell("dumpsys activity activities | grep mResumedActivity"))
        return m.group(1) if m else ""

    def ajuste(self, clave):
        v = self.shell("settings get global " + clave)
        return None if v in ("null", "") else v

    def resuelve(self, dominio):
        m = re.search(r"\((\d+\.\d+\.\d+\.\d+)\)", self.shell(f"ping -c 1 -W 3 {dominio} 2>&1", timeout=15))
        return m.group(1) if m else None

    # --- diario (para deshacer)
    def ruta_diario(self):
        return os.path.join(self.dispositivo["carpeta"], "diario.json")

    def leer_diario(self):
        try:
            with open(self.ruta_diario(), encoding="utf-8-sig") as f:
                datos = json.load(f)
            return datos if isinstance(datos, list) else [datos]
        except (OSError, ValueError):
            return []

    def guardar_diario(self, diario):
        guardar_json(self.ruta_diario(), diario)

    def anotar(self, lote, paso, tipo, objetivo, previo, nuevo):
        if self.simulacion:
            return
        d = self.leer_diario()
        d.append({"n": len(d) + 1, "lote": lote, "paso": paso, "tipo": tipo, "objetivo": objetivo, "previo": previo,
                  "nuevo": nuevo, "fecha": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"), "deshecho": False})
        self.guardar_diario(d)

    def pendientes(self):
        return [e for e in self.leer_diario() if isinstance(e, dict) and not e.get("deshecho")]

    def ultimo_lote(self):
        """Entradas pendientes del último lote (el último paso aplicado), o [] si no hay nada que deshacer."""
        p = self.pendientes()
        if not p:
            return []
        lote = max(p, key=lambda e: e.get("n", 0)).get("lote")
        return [e for e in p if e.get("lote") == lote]

    # --- copia de seguridad
    def copia_seguridad(self):
        carpeta = os.path.join(self.dispositivo["carpeta"], "copias", datetime.datetime.now().strftime("%Y-%m-%d_%H%M"))
        os.makedirs(carpeta, exist_ok=True)
        self.log("# " + self.t("bk.title", carpeta), "title")
        self.explicar(self.t("exp.listPkgs"))
        self.log("> adb shell pm list packages -u -f / -e / -d / -s", "cmd")
        todos = self.paquetes("-u -f")
        hab, des, sis, inst = set(self.paquetes("-e")), set(self.paquetes("-d")), set(self.paquetes("-s -u")), set(self.paquetes())
        filas = []
        for linea in todos:
            ruta, _, pkg = linea.rpartition("=")
            estado = "uninstalled_for_user" if pkg not in inst else "disabled" if pkg in des else "enabled" if pkg in hab else "unknown"
            filas.append((pkg, estado, "system" if pkg in sis else "third_party", ruta))
        with open(os.path.join(carpeta, "paquetes.csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["package", "state", "type", "apk_path"])
            w.writerows(sorted(filas))
        self.item(self.t("bk.saved", len(filas)), "out")
        launcher = self.leer_tv(self.t("exp.readHome"), CMD_HOME)
        modo, servidor = self.ajuste("private_dns_mode") or "", self.ajuste("private_dns_specifier") or ""
        d = self.dispositivo
        with open(os.path.join(carpeta, "estado.txt"), "w", encoding="utf-8-sig") as f:
            f.write(f"{self.t('app.name')} v{VERSION} (author: {AUTOR})\n"
                    f"Date: {datetime.datetime.now().isoformat(timespec='seconds')}\n"
                    f"Model: {d['modelo']} ({d['interno']})  Android: {d['android']}  Serial: {d['serie']}\n\n"
                    f"[Launcher]\n{launcher}\n\n[Private DNS]\nprivate_dns_mode={modo}\nprivate_dns_specifier={servidor}\n")
        self.explicar(self.t("exp.screencap"))
        self.log("> adb exec-out screencap -p", "cmd")
        png = self.adb_cmd(["exec-out", "screencap", "-p"], binario=True, timeout=30)
        if png:   # adb no devolvió imagen: no se deja un PNG vacío
            with open(os.path.join(carpeta, "captura.png"), "wb") as f:
                f.write(png)
        self.item(self.t("bk.done", carpeta), "ok")
        return carpeta

    # --- aplicar pasos
    def nuevo_lote(self):
        """Identificador de un paso aplicado: fecha y hora + contador (dos pasos en el mismo segundo no se mezclan)."""
        return f"{datetime.datetime.now():%Y%m%d-%H%M%S}-{next(self._lotes) % 1000}"

    def aplicar_paso(self, paso):
        self.log("", "info")
        self.log(f"=== {self.t('step.' + paso['id'] + '.title')} ===", "title")
        lote = self.nuevo_lote()
        return {"deshabilitar": self._paso_deshabilitar, "launcher": self._paso_launcher,
                "dns": self._paso_adguard, "adid": self._paso_id_publicidad}[paso["tipo"]](paso, lote)

    def _paso_deshabilitar(self, paso, lote):
        self.explicar(self.t("exp.queryPkgs"))
        inst, des = set(self.paquetes()), set(self.paquetes("-d"))
        for pkg in paso["paquetes"]:
            desc = self.t("pkg." + pkg)
            if not self.seleccion.get(pkg):
                self.item(self.t("dis.unchecked", pkg, desc), "dim")
                continue
            if pkg in PROTEGIDOS:
                self.item(self.t("dis.protected", pkg), "warn")
                continue
            if pkg not in inst:
                self.item(self.t("dis.notInstalled", pkg, desc), "dim")
                continue
            if pkg in des:
                self.item(self.t("dis.already", pkg, desc), "dim")
                continue
            salida = self.escribir_tv(self.t("exp.disable", desc), "pm disable-user --user 0 " + pkg)
            if salida != SIMULADO and "new state: disabled-user" not in salida:
                self.item(self.t("dis.error", pkg), "error")
                return False
            self.anotar(lote, paso["id"], "paquete", pkg, "enabled", "disabled-user")
        return True

    def _paso_launcher(self, paso, lote):
        if TVLAUNCHER in self.paquetes("-d"):
            self.item(self.t("ln.already"), "dim")
            return True
        self.explicar(self.t("exp.findHomes"))
        homes = self.launchers_disponibles()
        alt = None
        for pkg, nombre in LAUNCHERS_ALTERNATIVOS:
            comp = next((h for h in homes if h.startswith(pkg + "/")), None)
            if comp:
                alt = (comp, pkg, nombre)
                break
        if not alt:
            self.item(self.t("ln.none"), "error")
            return False
        comp, pkg, nombre = alt
        self.item(self.t("ln.found", nombre, comp), "ok")
        previo = self.home_actual()
        self.item(self.t("ln.current", previo), "out")
        if self.simulacion:
            self.log("> adb shell am start -n " + comp, "cmd")
            self.item(self.t("ln.simOpen"), "dim")
        else:
            self.escribir_tv(self.t("exp.openLauncher", nombre), "am start -n " + comp)
            time.sleep(4)
            fg = self.app_primer_plano()
            if fg != pkg:
                self.item(self.t("ln.notOpened", nombre, fg), "error")
                return False
            self.item(self.t("ln.works", nombre), "ok")
        salida = self.escribir_tv(self.t("exp.setHome", nombre), "cmd package set-home-activity " + comp)
        if salida != SIMULADO and "Success" not in salida:
            self.item(self.t("ln.setFail"), "error")
            return False
        self.anotar(lote, paso["id"], "home", "home", previo, comp)
        salida = self.escribir_tv(self.t("exp.disableTv"), "pm disable-user --user 0 " + TVLAUNCHER)
        if salida != SIMULADO and "disabled-user" not in salida:
            self.item(self.t("ln.disFail"), "error")
            self.deshacer_lote(lote)
            return False
        self.anotar(lote, paso["id"], "paquete", TVLAUNCHER, "enabled", "disabled-user")
        if not self.simulacion:
            self.escribir_tv(self.t("exp.pressHome"), "input keyevent KEYCODE_HOME")
            time.sleep(4)
            fg = self.app_primer_plano()
            if fg != pkg:
                self.item(self.t("ln.homeFail", nombre, fg), "error")
                self.deshacer_lote(lote)
                return False
            self.item(self.t("ln.done", nombre), "ok")
        return True

    def _paso_adguard(self, paso, lote):
        self.explicar(self.t("exp.readDns"))
        modo, serv = self.ajuste("private_dns_mode"), self.ajuste("private_dns_specifier")
        self.item(self.t("dns.now", modo or "", serv or ""), "out")
        if modo == "hostname" and serv == DNS_SERVIDOR:
            self.item(self.t("dns.already"), "dim")
            return True
        self.escribir_tv(self.t("exp.dnsServer", DNS_SERVIDOR), "settings put global private_dns_specifier " + DNS_SERVIDOR)
        self.anotar(lote, paso["id"], "ajuste", "private_dns_specifier", serv, DNS_SERVIDOR)
        self.escribir_tv(self.t("exp.dnsMode"), "settings put global private_dns_mode hostname")
        self.anotar(lote, paso["id"], "ajuste", "private_dns_mode", modo, "hostname")
        if self.simulacion:
            return True
        time.sleep(5)
        self.explicar(self.t("exp.checkNet"))
        g, n = self.resuelve("google.com"), self.resuelve("netflix.com")
        self.item(f"google.com -> {g}   netflix.com -> {n}", "out")
        if not g or g in RESPUESTAS_BLOQUEO:
            self.item(self.t("dns.noResolve"), "error")
            self.deshacer_lote(lote)
            return False
        # Subdominio inventado: no puede estar en la caché DNS de Android, así que la respuesta es la real.
        prueba = f"check{random.randint(10000, 99999)}.doubleclick.net"  # noqa: S311 (no es criptografía)
        self.explicar(self.t("exp.checkBlock", prueba))
        d = self.resuelve(prueba)
        self.item(f"{prueba} -> {d}  {self.t('dns.blockedHint')}", "out")
        if d not in RESPUESTAS_BLOQUEO:
            self.item(self.t("dns.notBlocked"), "error")
            self.deshacer_lote(lote)
            return False
        self.item(self.t("dns.ok"), "ok")
        return True

    def _paso_id_publicidad(self, _paso, _lote):   # misma firma que los demás pasos; este no anota nada
        salida = self.escribir_tv(self.t("exp.adsScreen"), "am start -a com.google.android.gms.settings.ADS_PRIVACY")
        if salida != SIMULADO and "Error" in salida:
            self.item(self.t("adid.fail"), "warn")
        self.item(self.t("adid.instr"), "warn")
        return "manual"

    # --- deshacer
    def _deshacer_entrada(self, e):
        """Deshace una entrada del diario. El aviso de error lo da quien llama (_deshacer_conjunto)."""
        tipo, obj, previo = e.get("tipo"), e.get("objetivo"), e.get("previo")
        if not valor_seguro(obj) or (previo and not valor_seguro(previo)):
            return False
        if tipo == "paquete":
            salida = self.escribir_tv(self.t("exp.enable", obj), "pm enable " + obj)
            return salida == SIMULADO or "new state: enabled" in salida
        if tipo == "home":
            if not previo:
                self.item(self.t("un.noPrev"), "warn")
                return True
            salida = self.escribir_tv(self.t("exp.homeBack", previo), "cmd package set-home-activity " + previo)
            return salida == SIMULADO or "Success" in salida
        if tipo == "ajuste":
            if previo:
                salida = self.escribir_tv(self.t("exp.restoreSetting", obj, previo), f"settings put global {obj} {previo}")
            else:
                salida = self.escribir_tv(self.t("exp.delSetting", obj), "settings delete global " + obj)
            if obj == "private_dns_mode":
                self.item(self.t("un.dnsCache"), "dim")
            return not re.search(r"Exception|Error|Unknown", salida or "")
        return False

    def _deshacer_conjunto(self, entradas):
        """Deshace en orden inverso (lo último primero) y marca en el diario lo deshecho. Se guarda tras cada
        entrada: si algo se corta a mitad, el diario refleja exactamente lo que ya se ha deshecho."""
        diario = self.leer_diario()
        por_numero = {x.get("n"): x for x in diario if isinstance(x, dict)}
        ok = True
        for e in sorted(entradas, key=lambda x: x.get("n", 0), reverse=True):
            if not self._deshacer_entrada(e):
                self.item(self.t("un.error", e.get("objetivo")), "error")
                ok = False
            elif not self.simulacion and e.get("n") in por_numero:
                por_numero[e["n"]]["deshecho"] = True
                self.guardar_diario(diario)
        if not self.simulacion and any(e.get("tipo") == "home" for e in entradas):
            self.escribir_tv(self.t("exp.homeRestored"), "input keyevent KEYCODE_HOME")
        return ok

    def deshacer_lote(self, lote):
        self.log("# " + self.t("un.title"), "title")
        return self._deshacer_conjunto([e for e in self.pendientes() if e.get("lote") == lote])

    def deshacer_ultimo(self):
        entradas = self.ultimo_lote()
        if not entradas:
            self.item(self.t("un.none"), "dim")
            return True
        self.log("", "info")
        self.log(self.t("un.lastTitle", self.t(f"step.{entradas[0].get('paso')}.title"), len(entradas)), "title")
        return self._deshacer_conjunto(entradas)

    def deshacer_todo(self):
        p = self.pendientes()
        if not p:
            self.item(self.t("un.none"), "dim")
            return True
        self.log("", "info")
        self.log(self.t("un.allTitle", len(p)), "title")
        return self._deshacer_conjunto(p)
