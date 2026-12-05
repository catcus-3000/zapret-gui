import customtkinter as ctk
import time
import threading
import socket
import ssl
import json
import os
import sys
import ctypes
import subprocess
from datetime import datetime
from tkinter import filedialog

if sys.platform == "win32":
    import winsound
else:
    winsound = None

try:
    from PIL import Image
    import pystray
    HAS_TRAY = True
except ImportError:
    HAS_TRAY = False

# ============================================================
# ПУТИ (правильно работают и в .py, и в собранном .exe)
# ============================================================
if getattr(sys, "frozen", False):
    # Запущено из собранного exe
    BASE_DIR = os.path.dirname(sys.executable)
    ASSETS_DIR = os.path.join(sys._MEIPASS, "assets")
else:
    # Запущено из исходников
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    ASSETS_DIR = os.path.join(BASE_DIR, "assets")

SETTINGS_PATH = os.path.join(BASE_DIR, "settings.json")
ICON_PATH = os.path.join(ASSETS_DIR, "icon.ico")
LOGO_PATH = os.path.join(ASSETS_DIR, "logo.png")
WHITELIST_PATH = os.path.join(BASE_DIR, "whitelist.txt")
DEFAULT_WHITELIST = ["qwen.ai", "chat.qwen.ai"]
ERROR_LOG_PATH = os.path.join(BASE_DIR, "zapret_gui_error.log")

# ============================================================
# ТЕМЫ
# ============================================================
THEMES = {
    "Modern Dark": {
        "appearance": "Dark", "font": "Segoe UI",
        "bg": "#1B1D23", "surface": "#24262E", "surface2": "#2E313A",
        "accent": "#3B82F6", "accent_hover": "#2563EB", "on_accent": "#FFFFFF",
        "primary": "#3B82F6", "primary_hover": "#2563EB",
        "text": "#F2F4F8", "dim": "#8B90A0",
        "border": "#3A3E4A", "border_strong": "#4A4F5E",
        "success": "#3FB950", "danger": "#F85149",
        "log_bg": "#101216", "log_fg": "#7CFC9A",
        "bevel": False, "sound": "dark",
    },
    "Modern Light": {
        "appearance": "Light", "font": "Segoe UI",
        "bg": "#EEF1F6", "surface": "#FFFFFF", "surface2": "#E2E7F0",
        "accent": "#2563EB", "accent_hover": "#1D4ED8", "on_accent": "#FFFFFF",
        "primary": "#2563EB", "primary_hover": "#1D4ED8",
        "text": "#1A2233", "dim": "#5C6577",
        "border": "#C9D2E0", "border_strong": "#AAB6C9",
        "success": "#1F8F3A", "danger": "#D64545",
        "log_bg": "#FFFFFF", "log_fg": "#1F6A3D",
        "bevel": False, "sound": "light",
    },
    "Windows XP Classic": {
        "appearance": "Light", "font": "Tahoma",
        "bg": "#ECE9D8", "surface": "#F5F3E7", "surface2": "#E3DFCB",
        "accent": "#0054E3", "accent_hover": "#003FB0", "on_accent": "#FFFFFF",
        "primary": "#2E9B2E", "primary_hover": "#237F23",
        "text": "#1A1A1A", "dim": "#6B6B57",
        "border": "#ACA899", "border_strong": "#716F64",
        "success": "#2E9B2E", "danger": "#C0392B",
        "log_bg": "#000000", "log_fg": "#C0C0C0",
        "bevel": True, "sound": "xp",
    },
    "Windows XP Dark": {
        "appearance": "Dark", "font": "Tahoma",
        "bg": "#1E2230", "surface": "#272C3D", "surface2": "#323850",
        "accent": "#3A6EA5", "accent_hover": "#2C568A", "on_accent": "#FFFFFF",
        "primary": "#3A6EA5", "primary_hover": "#2C568A",
        "text": "#E8ECF5", "dim": "#8E96AD",
        "border": "#3E4560", "border_strong": "#556080",
        "success": "#4CAF50", "danger": "#E05555",
        "log_bg": "#0C0F18", "log_fg": "#9FC2E8",
        "bevel": True, "sound": "xp",
    },
    "Matrix": {
        "appearance": "Dark", "font": "Segoe UI",
        "bg": "#050A05", "surface": "#0A120A", "surface2": "#102010",
        "accent": "#00E63E", "accent_hover": "#00B830", "on_accent": "#001500",
        "primary": "#00E63E", "primary_hover": "#00B830",
        "text": "#00FF41", "dim": "#00A82C",
        "border": "#0F3A14", "border_strong": "#00C837",
        "success": "#00FF41", "danger": "#FF3B3B",
        "log_bg": "#000000", "log_fg": "#00FF41",
        "bevel": False, "sound": "matrix",
    },
    "Cyberpunk": {
        "appearance": "Dark", "font": "Segoe UI",
        "bg": "#07071A", "surface": "#0E0E28", "surface2": "#181840",
        "accent": "#FF2A6D", "accent_hover": "#D11A55", "on_accent": "#FFFFFF",
        "primary": "#FF2A6D", "primary_hover": "#D11A55",
        "text": "#05D9E8", "dim": "#6E7BB8",
        "border": "#2A2A5E", "border_strong": "#05D9E8",
        "success": "#05FFA0", "danger": "#FF3860",
        "log_bg": "#050514", "log_fg": "#05D9E8",
        "bevel": False, "sound": "cyber",
    },
}

# ============================================================
# СТРАТЕГИИ winws
# ============================================================
PRESETS = {
    "🌐 Универсальный": [
        "--wf-tcp=80,443", "--wf-udp=443,50000-50100",
        "--filter-tcp=80", "--dpi-desync=fake,fakedsplit",
        "--dpi-desync-autottl=2", "--dpi-desync-fooling=md5sig",
        "--new", "--filter-tcp=443", "--dpi-desync=fake,multidisorder",
        "--dpi-desync-split-pos=1,midsld", "--dpi-desync-repeats=6",
        "--dpi-desync-fooling=md5sig",
        "--new", "--filter-udp=443", "--dpi-desync=fake", "--dpi-desync-repeats=6",
        "--new", "--filter-udp=50000-50100", "--dpi-desync=fake,tamper",
        "--dpi-desync-repeats=6", "--dpi-desync-any-protocol",
    ],
    "🧯 Безопасный минимум": [
        "--wf-tcp=80,443", "--wf-udp=443,50000-50100",
        "--filter-tcp=443", "--dpi-desync=fake", "--dpi-desync-repeats=6",
        "--new", "--filter-udp=443", "--dpi-desync=fake", "--dpi-desync-repeats=6",
        "--new", "--filter-udp=50000-50100", "--dpi-desync=fake", "--dpi-desync-repeats=6",
    ],
    "🎬 YouTube (TLS)": [
        "--wf-tcp=443",
        "--filter-tcp=443", "--dpi-desync=fake,multidisorder",
        "--dpi-desync-split-pos=1,midsld", "--dpi-desync-repeats=6",
        "--dpi-desync-fooling=md5sig",
    ],
    "💬 Discord (UDP)": [
        "--wf-udp=443,50000-50100",
        "--filter-udp=443", "--dpi-desync=fake", "--dpi-desync-repeats=6",
        "--new", "--filter-udp=50000-50100", "--dpi-desync=fake,tamper",
        "--dpi-desync-repeats=6", "--dpi-desync-any-protocol",
    ],
    "🪶 Мягкий (split)": [
        "--wf-tcp=80,443",
        "--filter-tcp=80", "--dpi-desync=split2", "--dpi-desync-autottl=2",
        "--new", "--filter-tcp=443", "--dpi-desync=split2", "--dpi-desync-autottl=2",
    ],
}

SERVICE_KEYS = {"YouTube": "youtube", "Discord": "discord", "Telegram": "telegram",
                "Instagram": "instagram", "Twitter/X": "twitter"}


# ============================================================
# ЗВУК
# ============================================================
class SoundManager:
    enabled = True

    @classmethod
    def _run(cls, fn):
        if not cls.enabled or winsound is None:
            return
        threading.Thread(target=fn, daemon=True).start()

    @classmethod
    def theme_sound(cls, theme_name):
        kind = THEMES.get(theme_name, {}).get("sound", "dark")

        def play():
            try:
                if kind == "xp":
                    try:
                        winsound.PlaySound("SystemStart", winsound.SND_ALIAS | winsound.SND_ASYNC)
                    except Exception:
                        winsound.MessageBeep(winsound.MB_ICONASTERISK)
                elif kind == "dark":
                    winsound.Beep(220, 140); time.sleep(0.04); winsound.Beep(160, 200)
                elif kind == "light":
                    winsound.Beep(1200, 90); time.sleep(0.04)
                    winsound.Beep(1600, 110); time.sleep(0.04); winsound.Beep(2100, 180)
                elif kind == "matrix":
                    for f in (800, 1000, 1250):
                        winsound.Beep(f, 70); time.sleep(0.03)
                elif kind == "cyber":
                    winsound.Beep(1500, 90); time.sleep(0.09); winsound.Beep(1850, 90)
            except Exception:
                pass
        cls._run(play)

    @classmethod
    def click(cls, up=True):
        cls._run(lambda: winsound.Beep(700 if up else 420, 70))

    @classmethod
    def greeting(cls):
        def play():
            try:
                for f in (523, 659, 784, 1047):
                    winsound.Beep(f, 95); time.sleep(0.04)
            except Exception:
                pass
        cls._run(play)

    @classmethod
    def meow(cls):
        def play():
            try:
                winsound.Beep(650, 110); time.sleep(0.02)
                winsound.Beep(950, 140); time.sleep(0.02)
                winsound.Beep(520, 180)
            except Exception:
                pass
        cls._run(play)


# ============================================================
# ТЕМЫ: ПРИМЕНЕНИЕ
# ============================================================
class ThemeManager:
    def __init__(self, app):
        self.app = app
        self.current_theme = "Modern Dark"

    def theme(self):
        return THEMES[self.current_theme]

    def apply_theme(self, name, play_sound=True):
        if name not in THEMES:
            return
        old = self.current_theme
        self.current_theme = name
        t = self.theme()

        ctk.set_appearance_mode(t["appearance"])
        self.app.configure(fg_color=t["bg"])
        self.app._restyle(self.app, t)

        self.app.title_label.configure(
            text_color=t["text"],
            font=ctk.CTkFont(family=t["font"], size=24, weight="bold"))
        self.app.subtitle_label.configure(text_color=t["dim"])
        self.app.demo_chip.configure(fg_color=t["surface2"], text_color=t["dim"])
        self.app.tabview.configure(fg_color=t["surface"])
        self.app.timer_label.configure(text_color=t["dim"])
        self.app.hint_label.configure(text_color=t["dim"])
        self.app.footer_frame.configure(fg_color=t["surface"])
        self.app.footer_line.configure(fg_color=t["border"])
        self.app.footer_left.configure(text_color=t["dim"])
        self.app.footer_credit.configure(text_color=t["accent"])
        self.app.log_text.configure(
            fg_color=t["log_bg"], text_color=t["log_fg"], border_color=t["border"])
        self.app.white_text.configure(
            fg_color=t["surface2"], text_color=t["text"], border_color=t["border"])
        self.app.white_status.configure(text_color=t["dim"])
        self.app._refresh_status_colors()
        self.app._refresh_start_button()
        self.app._refresh_sound_button()
        self.app.progress.configure(fg_color=t["surface2"], progress_color=t["accent"])

        if play_sound and old != name:
            SoundManager.theme_sound(name)
        self.app.save_settings()


# ============================================================
# ПАСХАЛКА: ПРИВЕТ ОТ CATCUS
# ============================================================
CACTUS_LINES = [
    "       *   ",
    "     _ _   ",
    "   _| | |_ ",
    "  | | | | |",
    "  | |_| |_|",
    "  |_   _|  ",
    "    | |    ",
    "   _| |_   ",
    "  |_____|  ",
    "  \\_____/  ",
]
EGG_MESSAGE = ("Привет! Я catcus — Кот Кактус.\n"
               "Я придумал и собрал этот интерфейс.\n"
               "Мяу! Пусть интернет будет свободным!")


class CactusPopup(ctk.CTkToplevel):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self._jobs = []
        self._meow_count = 0
        t = app.theme_manager.theme()

        self.title("Привет от catcus")
        self.geometry("430x520")
        self.resizable(False, False)
        self.configure(fg_color=t["bg"])
        self.transient(app)
        self.protocol("WM_DELETE_WINDOW", self.close)
        if os.path.exists(ICON_PATH):
            self.after(200, self._set_icon)

        ctk.CTkLabel(self, text="🌵 Привет от catcus!",
                     font=ctk.CTkFont(family=t["font"], size=20, weight="bold"),
                     text_color=t["accent"]).pack(pady=(18, 6))

        self.art = ctk.CTkLabel(self, text="\n" * len(CACTUS_LINES),
                                font=ctk.CTkFont(family="Consolas", size=15),
                                text_color=t["success"], justify="left")
        self.art.pack(pady=4)

        self.cat = ctk.CTkLabel(self, text="",
                                font=ctk.CTkFont(family="Consolas", size=15, weight="bold"),
                                text_color=t["text"])
        self.cat.pack()

        self.msg = ctk.CTkLabel(self, text="",
                                font=ctk.CTkFont(family=t["font"], size=13),
                                text_color=t["text"], justify="left")
        self.msg.pack(pady=(10, 4), padx=24)

        self.counter = ctk.CTkLabel(self, text="мяу × 0",
                                    font=ctk.CTkFont(size=11), text_color=t["dim"])
        self.counter.pack()

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(pady=12)
        ctk.CTkButton(row, text="🐾 Мяу!", width=120, height=38,
                      fg_color=t["accent"], hover_color=t["accent_hover"],
                      text_color=t["on_accent"], command=self.meow).pack(side="left", padx=6)
        ctk.CTkButton(row, text="Закрыть", width=120, height=38,
                      fg_color=t["surface2"], hover_color=t["border"],
                      text_color=t["text"], command=self.close).pack(side="left", padx=6)

        ctk.CTkLabel(self, text="Кот Кактус • автор интерфейса",
                     font=ctk.CTkFont(size=10), text_color=t["dim"]).pack(side="bottom", pady=8)

        SoundManager.greeting()
        self._grow(0)

    def _set_icon(self):
        try:
            self.iconbitmap(ICON_PATH)
        except Exception:
            pass

    def _schedule(self, ms, fn):
        self._jobs.append(self.after(ms, fn))

    def _grow(self, i):
        if not self.winfo_exists():
            return
        n = len(CACTUS_LINES)
        if i <= n:
            shown = "\n".join(CACTUS_LINES[n - i:]) if i else ""
            self.art.configure(text="\n" * (n - i) + shown)
            self._schedule(110, lambda: self._grow(i + 1))
        else:
            self.cat.configure(text="(=^_^=)  ← это я")
            self._type(0)

    def _type(self, i):
        if not self.winfo_exists():
            return
        self.msg.configure(text=EGG_MESSAGE[:i])
        if i < len(EGG_MESSAGE):
            self._schedule(28, lambda: self._type(i + 1))

    def meow(self):
        self._meow_count += 1
        self.counter.configure(text=f"мяу × {self._meow_count}")
        self.cat.configure(text="(=^o^=)  ← мяу!!" if self._meow_count % 2 else "(=^_^=)  ← это я")
        SoundManager.meow()

    def close(self):
        for job in self._jobs:
            try:
                self.after_cancel(job)
            except Exception:
                pass
        self.destroy()


# ============================================================
# ГЛАВНОЕ ПРИЛОЖЕНИЕ
# ============================================================
class ZapretApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_default_color_theme("blue")

        self.title("Zapret GUI by catcus")
        self.geometry("880x700")
        self.resizable(False, False)

        self.is_running = False
        self.is_starting = False
        self.start_time = None
        self._timer_job = None
        self._pulse_job = None
        self._pulse_on = False
        self._seq_jobs = []
        self._egg = None
        self._proc = None
        self._proc_is_bat = False
        self._winws = None
        self._bundle = None
        self._bat_map = {}
        self._fb = 0
        self._tuning = False
        self._tune_list = []
        self._tune_i = 0
        self._tune_job = None
        self.services = {}
        self._tray_icon = None
        self._tray_thread = None
        self._tray_ready = False
        self._want_close = False

        self.settings = self._load_settings()
        SoundManager.enabled = self.settings.get("sound", True)
        self.theme_manager = ThemeManager(self)

        self._ensure_whitelist_file()
        self._build_header()
        self._build_tabs()
        self._build_footer()

        self.theme_manager.apply_theme(self.settings.get("theme", "Modern Dark"), play_sound=False)
        self.theme_menu.set(self.theme_manager.current_theme)
        self._restore_services()
        self._refresh_engine_hint()
        self._refresh_white_status()

        if os.path.exists(ICON_PATH):
            self.after(200, self._set_icon)

        # Сначала трей, потом перехват закрытия
        self.after(300, self._start_tray)
        self.after(800, self._install_close_handler)

        self.log("Приложение запущено. Привет от catcus! 🌵")

    # ---------- ТРЕЙ ----------
    def _get_tray_icon_image(self):
        self.log(f"🔍 ASSETS_DIR: {ASSETS_DIR}")
        self.log(f"🔍 logo.png: {os.path.exists(LOGO_PATH)}, icon.ico: {os.path.exists(ICON_PATH)}")

        if os.path.exists(LOGO_PATH):
            try:
                img = Image.open(LOGO_PATH)
                img = img.resize((64, 64), Image.LANCZOS)
                self.log("✅ Иконка загружена из logo.png")
                return img
            except Exception as e:
                self.log(f"⚠️ Ошибка logo.png: {e}")

        if os.path.exists(ICON_PATH):
            try:
                img = Image.open(ICON_PATH)
                img = img.resize((64, 64), Image.LANCZOS)
                self.log("✅ Иконка загружена из icon.ico")
                return img
            except Exception as e:
                self.log(f"⚠️ Ошибка icon.ico: {e}")

        self.log("❌ Иконка не найдена")
        return None

    def _start_tray(self):
        if not HAS_TRAY:
            self.log("⚠️ pystray не установлен — трей недоступен")
            return

        icon_img = self._get_tray_icon_image()
        if icon_img is None:
            self.log("⚠️ Иконка для трея не найдена")
            return

        menu = pystray.Menu(
            pystray.MenuItem("Показать окно", self._tray_show, default=True),
            pystray.MenuItem("Запустить / Остановить Zapret", self._tray_toggle),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Выход", self._tray_quit)
        )

        try:
            self._tray_icon = pystray.Icon("ZapretGUI", icon_img, "Zapret GUI", menu)
            self._tray_thread = threading.Thread(target=self._tray_icon.run, daemon=True)
            self._tray_thread.start()

            for i in range(30):
                time.sleep(0.1)
                if self._tray_icon.visible:
                    break

            if self._tray_icon.visible:
                self._tray_ready = True
                self.log("📌 Иконка добавлена в трей")
            else:
                self.log("⚠️ Трей не инициализировался за 3 секунды")
        except Exception as e:
            self.log(f"⚠️ Ошибка создания трея: {e}")
            try:
                with open(ERROR_LOG_PATH, "a", encoding="utf-8") as f:
                    f.write(f"{datetime.now()}: {e}\n")
            except Exception:
                pass

    def _install_close_handler(self):
        self.protocol("WM_DELETE_WINDOW", self._on_close_to_tray)

    def _tray_show(self, icon=None, item=None):
        self.after(0, self._show_window)

    def _show_window(self):
        self.deiconify()
        self.lift()
        self.focus_force()
        self.attributes('-topmost', True)
        self.after(100, lambda: self.attributes('-topmost', False))

    def _hide_to_tray(self):
        self.withdraw()

    def _tray_toggle(self, icon=None, item=None):
        self.after(0, self.toggle_zapret)

    def _tray_quit(self, icon=None, item=None):
        self._want_close = True
        self.after(0, self._on_close)

    # ---------- белый список ----------
    def _ensure_whitelist_file(self):
        if not os.path.exists(WHITELIST_PATH):
            try:
                with open(WHITELIST_PATH, "w", encoding="utf-8") as f:
                    f.write("\n".join(DEFAULT_WHITELIST) + "\n")
            except Exception:
                pass

    def _read_whitelist(self):
        try:
            with open(WHITELIST_PATH, "r", encoding="utf-8") as f:
                return [l.strip() for l in f if l.strip()]
        except Exception:
            return []

    def _refresh_white_status(self):
        n = len(self._read_whitelist())
        self.white_status.configure(
            text=f"Доменов в белом списке: {n}  •  файл: whitelist.txt")

    def save_whitelist(self):
        raw = self.white_text.get("1.0", "end").splitlines()
        clean = []
        for line in raw:
            d = line.strip().lower()
            if d and d not in clean:
                clean.append(d)
        try:
            with open(WHITELIST_PATH, "w", encoding="utf-8") as f:
                f.write("\n".join(clean) + ("\n" if clean else ""))
            self.white_text.delete("1.0", "end")
            self.white_text.insert("1.0", "\n".join(clean))
            self._refresh_white_status()
            SoundManager.click()
            self.log(f"💾 Белый список сохранён: {len(clean)} доменов")
        except Exception as e:
            self.log(f"❌ Белый список: {e}")

    def clear_whitelist(self):
        self.white_text.delete("1.0", "end")
        try:
            with open(WHITELIST_PATH, "w", encoding="utf-8") as f:
                f.write("")
            self._refresh_white_status()
            self.log("🧹 Белый список очищен")
        except Exception as e:
            self.log(f"❌ Белый список: {e}")

    def _whitelist_args(self):
        if self._read_whitelist():
            return ["--hostlist-exclude=" + WHITELIST_PATH]
        return []

    # ---------- сборка UI ----------
    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=25, pady=(16, 4))

        left = ctk.CTkFrame(header, fg_color="transparent")
        left.pack(side="left")
        self.title_label = ctk.CTkLabel(left, text="🛡️ Zapret GUI",
                                        font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(anchor="w")
        self.subtitle_label = ctk.CTkLabel(left, text="Обход DPI-блокировок • v1.12",
                                           font=ctk.CTkFont(size=12))
        self.subtitle_label.pack(anchor="w")

        right = ctk.CTkFrame(header, fg_color="transparent")
        right.pack(side="right")
        self.sound_btn = ctk.CTkButton(right, text="🔊 Звук", width=92, height=32,
                                       corner_radius=8, command=self.toggle_sound)
        self.sound_btn.pack(side="right", padx=(8, 0))
        self.demo_chip = ctk.CTkLabel(right, text="DEMO", corner_radius=8,
                                      width=64, height=28,
                                      font=ctk.CTkFont(size=11, weight="bold"))
        self.demo_chip.pack(side="right")

    def _build_tabs(self):
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(padx=25, pady=(8, 6), fill="both", expand=True)
        self.tab_main = self.tabview.add("Главная")
        self.tab_services = self.tabview.add("Сервисы")
        self.tab_white = self.tabview.add("Белый список")
        self.tab_presets = self.tabview.add("Пресеты")
        self.tab_settings = self.tabview.add("Настройки")
        self._build_main_tab()
        self._build_services_tab()
        self._build_white_tab()
        self._build_presets_tab()
        self._build_settings_tab()

    def _build_main_tab(self):
        self.status_label = ctk.CTkLabel(self.tab_main, text="● Остановлен",
                                         font=ctk.CTkFont(size=22, weight="bold"))
        self.status_label.pack(pady=(10, 2))
        self.timer_label = ctk.CTkLabel(self.tab_main, text="Время работы: 00:00:00",
                                        font=ctk.CTkFont(family="Consolas", size=13))
        self.timer_label.pack()

        strat_row = ctk.CTkFrame(self.tab_main, fg_color="transparent")
        strat_row.pack(pady=(6, 0))
        ctk.CTkLabel(strat_row, text="Стратегия:",
                     font=ctk.CTkFont(size=13)).pack(side="left", padx=(0, 8))
        self.strategy_menu = ctk.CTkOptionMenu(strat_row, values=list(PRESETS.keys()),
                                               width=280, command=self.on_strategy_change)
        self.strategy_menu.pack(side="left")
        self.strategy_menu.set(self.settings.get("strategy", "🌐 Универсальный"))

        self.start_btn = ctk.CTkButton(self.tab_main, text="▶  Запустить Zapret",
                                       font=ctk.CTkFont(size=16, weight="bold"),
                                       width=320, height=46, corner_radius=10,
                                       command=self.toggle_zapret)
        self.start_btn.pack(pady=(8, 4))
        self.tune_btn = ctk.CTkButton(self.tab_main, text="🎯 Автоподбор стратегии",
                                      font=ctk.CTkFont(size=13, weight="bold"),
                                      width=320, height=34, corner_radius=8,
                                      command=self.toggle_tune)
        self.tune_btn.pack(pady=(0, 6))
        self.progress = ctk.CTkProgressBar(self.tab_main, width=320, height=8)
        self.progress.set(0)
        self.progress.pack()
        self.hint_label = ctk.CTkLabel(self.tab_main, text="", font=ctk.CTkFont(size=11))
        self.hint_label.pack(pady=(4, 2))

        row = ctk.CTkFrame(self.tab_main, fg_color="transparent")
        row.pack(pady=4)
        for label, host in (("📡 YouTube", "youtube.com"),
                            ("📡 Discord", "discord.com"),
                            ("📡 Telegram", "telegram.org")):
            ctk.CTkButton(row, text=label, width=140, height=32,
                          command=lambda h=host: self.test_connection(h)).pack(side="left", padx=5)

        ctk.CTkLabel(self.tab_main, text="📝 Журнал событий:",
                     font=ctk.CTkFont(size=12, weight="bold"),
                     anchor="w").pack(fill="x", padx=30, pady=(6, 3))
        self.log_text = ctk.CTkTextbox(self.tab_main, height=90,
                                       font=ctk.CTkFont(family="Consolas", size=11),
                                       border_width=1, corner_radius=8)
        self.log_text.pack(fill="x", padx=30, pady=(0, 8))
        self.log_text.configure(state="disabled")

    def _build_services_tab(self):
        ctk.CTkLabel(self.tab_services, text="Выбери сервисы для обхода",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(16, 10))
        items = [("YouTube", "fake", "📺"), ("Discord", "md5br", "💬"),
                 ("Telegram", "split", "✈️"), ("Instagram", "auto", "📷"),
                 ("Twitter/X", "fake", "🐦"), ("Обходить всё", "universal", "🌐")]
        for name, strategy, emoji in items:
            cb = ctk.CTkCheckBox(self.tab_services,
                                 text=f"{emoji}  {name}  →  стратегия: {strategy}",
                                 font=ctk.CTkFont(size=13))
            cb.pack(anchor="w", padx=60, pady=7)
            self.services[name] = cb
        ctk.CTkLabel(self.tab_services,
                     text="Списки доменов ищутся по всей папке проекта.\n"
                          "«Обходить всё» или пустой выбор = без списков.\n"
                          "Сайты из вкладки «Белый список» не трогаются.",
                     font=ctk.CTkFont(size=11), justify="left").pack(padx=60, anchor="w")
        ctk.CTkButton(self.tab_services, text="💾 Применить настройки",
                      width=250, height=40,
                      command=self.apply_services_config).pack(pady=14)

    def _build_white_tab(self):
        ctk.CTkLabel(self.tab_white, text="🛡️ Белый список: сайты, которые zapret не трогает",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(14, 4))
        ctk.CTkLabel(self.tab_white,
                     text="По одному домену в строке. Рабочие сайты сюда,\n"
                          "чтобы обход их не ломал.",
                     font=ctk.CTkFont(size=11), justify="left").pack()

        self.white_text = ctk.CTkTextbox(self.tab_white, height=170,
                                         font=ctk.CTkFont(family="Consolas", size=12),
                                         border_width=1, corner_radius=8)
        self.white_text.pack(fill="x", padx=40, pady=(10, 6))
        self.white_text.insert("1.0", "\n".join(self._read_whitelist()))

        row = ctk.CTkFrame(self.tab_white, fg_color="transparent")
        row.pack(pady=4)
        ctk.CTkButton(row, text="💾 Сохранить", width=160, height=36,
                      command=self.save_whitelist).pack(side="left", padx=6)
        ctk.CTkButton(row, text="🧹 Очистить", width=160, height=36,
                      command=self.clear_whitelist).pack(side="left", padx=6)

        self.white_status = ctk.CTkLabel(self.tab_white, text="", font=ctk.CTkFont(size=11))
        self.white_status.pack(pady=(8, 0))

    def _build_presets_tab(self):
        ctk.CTkLabel(self.tab_presets, text="⚡ Быстрые пресеты",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(16, 4))
        ctk.CTkLabel(self.tab_presets, text="Одна кнопка — готовая настройка",
                     font=ctk.CTkFont(size=12)).pack()
        presets = [("🎬 Только YouTube", ["YouTube"]),
                   ("💬 Только Discord", ["Discord"]),
                   ("📺 YouTube + Discord", ["YouTube", "Discord"]),
                   ("🌐 Все соцсети", ["YouTube", "Discord", "Instagram", "Twitter/X"]),
                   ("🚀 Максимальный обход", ["Обходить всё"])]
        for name, svc in presets:
            ctk.CTkButton(self.tab_presets, text=name, width=350, height=40,
                          corner_radius=8,
                          command=lambda s=svc, n=name: self.apply_preset(s, n)).pack(pady=7)

    def _build_settings_tab(self):
        sf = ctk.CTkScrollableFrame(self.tab_settings)
        sf.pack(fill="both", expand=True, padx=8, pady=8)

        ctk.CTkLabel(sf, text="🎨 Тема оформления",
                     font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w", padx=20, pady=(12, 8))
        self.theme_menu = ctk.CTkOptionMenu(sf, values=list(THEMES.keys()), width=300,
                                            command=self.on_theme_change)
        self.theme_menu.pack(anchor="w", padx=30, pady=4)

        ctk.CTkLabel(sf, text="⚙️ Система",
                     font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w", padx=20, pady=(20, 8))
        self.autostart_btn = ctk.CTkButton(sf, text="", width=350, height=38,
                                           command=self.toggle_autostart)
        self.autostart_btn.pack(anchor="w", padx=30, pady=4)
        self._refresh_autostart_text()
        for text, cmd in (("🔍 Проверить файлы zapret", self.check_zapret_files),
                          ("💾 Экспортировать настройки", self.export_settings),
                          ("📂 Импортировать настройки", self.import_settings),
                          ("🗑️ Сбросить настройки", self.reset_settings)):
            ctk.CTkButton(sf, text=text, width=350, height=38,
                          command=cmd).pack(anchor="w", padx=30, pady=4)

        ctk.CTkLabel(sf, text="ℹ️ О программе",
                     font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w", padx=20, pady=(20, 8))
        ctk.CTkLabel(sf, text="Zapret GUI v1.12 • Python + CustomTkinter\nИнтерфейс: catcus (Кот Кактус 🌵🐱)",
                     font=ctk.CTkFont(size=11), justify="left").pack(anchor="w", padx=30)

    def _build_footer(self):
        self.footer_line = ctk.CTkFrame(self, height=1, corner_radius=0)
        self.footer_line.pack(fill="x", side="bottom")
        self.footer_frame = ctk.CTkFrame(self, height=36, corner_radius=0)
        self.footer_frame.pack(fill="x", side="bottom")
        self.footer_left = ctk.CTkLabel(self.footer_frame,
                                        text="Zapret GUI • интерфейс catcus",
                                        font=ctk.CTkFont(size=11))
        self.footer_left.pack(side="left", padx=20, pady=6)
        self.footer_credit = ctk.CTkLabel(self.footer_frame,
                                          text="🌵 интерфейс сделал catcus",
                                          font=ctk.CTkFont(size=12, weight="bold"),
                                          cursor="hand2")
        self.footer_credit.pack(side="right", padx=20, pady=6)
        self.footer_credit.bind("<Button-1>", lambda e: self.open_egg())
        self.footer_credit.bind("<Enter>", lambda e: self._credit_hover(True))
        self.footer_credit.bind("<Leave>", lambda e: self._credit_hover(False))

    def _credit_hover(self, on):
        t = self.theme_manager.theme()
        f = self.footer_credit.cget("font")
        self.footer_credit.configure(
            font=ctk.CTkFont(family=f.cget("family"), size=f.cget("size"),
                             weight="bold", underline=on),
            text_color=t["accent_hover"] if on else t["accent"])

    # ---------- покраска виджетов ----------
    def _restyle(self, widget, t):
        semantic = {self.status_label, self.timer_label, self.hint_label, self.title_label,
                    self.subtitle_label, self.demo_chip, self.footer_left, self.footer_credit,
                    self.log_text, self.start_btn, self.sound_btn, self.progress,
                    self.white_text, self.white_status}
        for w in widget.winfo_children():
            if isinstance(w, ctk.CTkToplevel):
                continue
            try:
                if isinstance(w, ctk.CTkSegmentedButton):
                    w.configure(fg_color=t["surface2"], selected_color=t["accent"],
                                selected_hover_color=t["accent_hover"],
                                unselected_color=t["surface2"],
                                unselected_hover_color=t["border"],
                                text_color=t["text"],
                                font=ctk.CTkFont(family=t["font"], size=13, weight="bold"))
                elif isinstance(w, ctk.CTkScrollableFrame):
                    w.configure(fg_color=t["surface"],
                                scrollbar_button_color=t["border_strong"],
                                scrollbar_button_hover_color=t["accent"])
                elif isinstance(w, ctk.CTkFrame):
                    if w.cget("fg_color") != "transparent" and w not in (self.footer_frame, self.footer_line):
                        w.configure(fg_color=t["surface"])
                elif isinstance(w, ctk.CTkButton) and w not in semantic:
                    w.configure(fg_color=t["accent"], hover_color=t["accent_hover"],
                                text_color=t["on_accent"],
                                corner_radius=6 if t["bevel"] else 10,
                                border_width=2 if t["bevel"] else 0,
                                border_color=t["border_strong"])
                elif isinstance(w, ctk.CTkLabel) and w not in semantic:
                    w.configure(text_color=t["text"])
                elif isinstance(w, ctk.CTkCheckBox):
                    w.configure(fg_color=t["accent"], hover_color=t["accent_hover"],
                                border_color=t["border_strong"], text_color=t["text"],
                                checkmark_color=t["on_accent"])
                elif isinstance(w, ctk.CTkOptionMenu):
                    w.configure(fg_color=t["accent"], button_color=t["accent_hover"],
                                button_hover_color=t["border_strong"],
                                text_color=t["on_accent"],
                                dropdown_fg_color=t["surface"],
                                dropdown_text_color=t["text"],
                                dropdown_hover_color=t["surface2"])
            except Exception:
                pass
            self._restyle(w, t)

    # ---------- поиск движка и сборки ----------
    def _find_winws(self):
        if self._winws and os.path.exists(self._winws):
            return self._winws
        skip = {"assets", "__pycache__", "build", "dist", ".git", "_MEIPASS"}
        found = None
        for dirpath, dirs, files in os.walk(BASE_DIR):
            dirs[:] = [d for d in dirs if d not in skip]
            for f in files:
                low = f.lower()
                if low.startswith("winws") and low.endswith(".exe"):
                    path = os.path.join(dirpath, f)
                    if low == "winws.exe":
                        self._winws = path
                        return path
                    if found is None:
                        found = path
        if found:
            self._winws = found
        return found

    def _find_bundle(self, winws):
        rel = os.path.relpath(winws, BASE_DIR)
        parts = rel.split(os.sep)
        if parts[0] == "..":
            return os.path.dirname(winws)
        return os.path.join(BASE_DIR, parts[0])

    def _refresh_engine_hint(self):
        path = self._find_winws()
        if path:
            self._bundle = self._find_bundle(path)
            self._bat_map = {}
            try:
                for f in sorted(os.listdir(self._bundle)):
                    if f.lower().startswith("general") and f.lower().endswith(".bat"):
                        self._bat_map["📦 " + os.path.splitext(f)[0]] = os.path.join(self._bundle, f)
            except Exception:
                pass
            values = list(PRESETS.keys()) + list(self._bat_map.keys())
            self.strategy_menu.configure(values=values)
            if self.strategy_menu.get() not in values:
                self.strategy_menu.set(values[0])
            self.demo_chip.configure(text="ENGINE")
            self.hint_label.configure(
                text=f"Сборка: {os.path.basename(self._bundle)} • движок: {os.path.relpath(path, BASE_DIR)}")
        else:
            self._bundle = None
            self._bat_map = {}
            self.strategy_menu.configure(values=list(PRESETS.keys()))
            self.demo_chip.configure(text="DEMO")
            self.hint_label.configure(
                text="движок (winws*.exe) не найден — работает демо")

    def _hostlist_args(self):
        selected = [n for n, cb in self.services.items() if cb.get()]
        if not selected or "Обходить всё" in selected:
            return []
        skip = {"assets", "__pycache__", "build", "dist", ".git", "_MEIPASS"}
        txts = []
        for dirpath, dirs, files in os.walk(BASE_DIR):
            dirs[:] = [d for d in dirs if d not in skip]
            for f in files:
                if f.lower().endswith(".txt"):
                    txts.append(os.path.join(dirpath, f))
        args, missing = [], []
        for name in selected:
            key = SERVICE_KEYS.get(name)
            if not key:
                continue
            match = next((p for p in txts if key in os.path.basename(p).lower()), None)
            if match:
                args.append("--hostlist=" + match)
            else:
                missing.append(name)
        if missing:
            self.log(f"ℹ️ Списки не найдены для: {', '.join(missing)}")
            return []
        return args

    def _build_command(self):
        preset = PRESETS.get(self.strategy_menu.get(), PRESETS["🧯 Безопасный минимум"])
        host = self._hostlist_args()
        excl = self._whitelist_args()
        out = []
        inserted = False
        for a in preset:
            out.append(a)
            if a.startswith("--filter-"):
                out.extend(host)
                out.extend(excl)
                inserted = True
        if excl and not inserted:
            out.extend(excl)
        return out

    # ---------- статус / запуск ----------
    def _refresh_status_colors(self):
        t = self.theme_manager.theme()
        if self._tuning:
            self.status_label.configure(
                text=f"● Подбор {self._tune_i + 1}/{len(self._tune_list)}…",
                text_color=t["accent"])
        elif self.is_running:
            self.status_label.configure(text="● Работает", text_color=t["success"])
        elif self.is_starting:
            self.status_label.configure(text="● Запуск…", text_color=t["accent"])
        else:
            self.status_label.configure(text="● Остановлен", text_color=t["danger"])

    def _refresh_start_button(self):
        t = self.theme_manager.theme()
        if self.is_running:
            self.start_btn.configure(text="⏹  Остановить Zapret", fg_color=t["danger"],
                                     hover_color="#B23636", text_color="#FFFFFF")
        else:
            self.start_btn.configure(text="▶  Запустить Zapret", fg_color=t["primary"],
                                     hover_color=t["primary_hover"], text_color="#FFFFFF")

    def _refresh_tune_button(self):
        t = self.theme_manager.theme()
        if self._tuning:
            self.tune_btn.configure(text="⏹ Отменить подбор", fg_color=t["danger"],
                                    hover_color="#B23636", text_color="#FFFFFF")
        else:
            self.tune_btn.configure(text="🎯 Автоподбор стратегии", fg_color=t["accent"],
                                    hover_color=t["accent_hover"], text_color=t["on_accent"])

    def toggle_zapret(self):
        if self.is_starting:
            return
        if self._tuning:
            self._tuning = False
            self._cancel_job("_tune_job")
            self._refresh_tune_button()
        if not self.is_running:
            self._fb = 0
            engine = self._find_winws()
            if engine and not self._is_admin():
                self.log("❌ Нужны права администратора!")
                return
            if engine:
                sel = self.strategy_menu.get()
                if sel in self._bat_map:
                    self._start_bat(self._bat_map[sel])
                else:
                    self._start_real(engine)
            else:
                self._start_demo()
        else:
            self._stop_engine()
            self.is_running = False
            self._cancel_job("_timer_job")
            self._cancel_job("_pulse_job")
            self.timer_label.configure(text="Время работы: 00:00:00")
            self.progress.set(0)
            self._refresh_status_colors()
            self._refresh_start_button()
            SoundManager.click(up=False)
            self.log("Zapret остановлен")

    # ---------- автоподбор ----------
    def toggle_tune(self):
        if self._tuning:
            self._tuning = False
            self._cancel_job("_tune_job")
            self._stop_engine()
            self.is_running = False
            self._cancel_job("_timer_job")
            self._cancel_job("_pulse_job")
            self.start_btn.configure(state="normal")
            self._refresh_tune_button()
            self._refresh_status_colors()
            self._refresh_start_button()
            self.log("⏹ Подбор отменён")
            return
        engine = self._find_winws()
        if not engine:
            self.log("❌ Для автоподбора нужен движок")
            return
        if not self._is_admin():
            self.log("❌ Нужны права администратора!")
            return
        if not self._bat_map:
            self.log("❌ В сборке не найдено general*.bat")
            return
        self._tuning = True
        self._tune_list = list(self._bat_map.keys())
        self._tune_i = 0
        self.start_btn.configure(state="disabled")
        self._refresh_tune_button()
        self.log(f"🎯 Автоподбор: перебираю {len(self._tune_list)} пресетов")
        self._tune_step()

    def _tune_step(self):
        if not self._tuning:
            return
        if self._tune_i >= len(self._tune_list):
            self._tuning = False
            self._stop_engine()
            self.is_running = False
            self._cancel_job("_timer_job")
            self._cancel_job("_pulse_job")
            self.start_btn.configure(state="normal")
            self._refresh_tune_button()
            self._refresh_status_colors()
            self._refresh_start_button()
            self.log("😞 Ни один пресет не пробил youtube")
            return
        name = self._tune_list[self._tune_i]
        self._stop_engine()
        self.is_running = False
        self._cancel_job("_timer_job")
        self._cancel_job("_pulse_job")
        self.strategy_menu.set(name)
        self._refresh_status_colors()
        self.log(f"🎯 [{self._tune_i + 1}/{len(self._tune_list)}] Пробую: {name}")
        self._start_bat(self._bat_map[name], quiet=True)
        self._tune_job = self.after(3000, lambda n=name: self._tune_probe(n))

    def _tune_probe(self, name):
        if not self._tuning:
            return
        def run():
            ok = self._probe_tls("youtube.com")
            self.after(0, lambda: self._tune_result(name, ok))
        threading.Thread(target=run, daemon=True).start()

    def _tune_result(self, name, ok):
        if not self._tuning:
            return
        if ok:
            self._tuning = False
            self.start_btn.configure(state="normal")
            self._refresh_tune_button()
            self.save_settings()
            self._refresh_status_colors()
            self.log(f"✅ youtube пробился на: {name}")
        else:
            self.log(f"❌ {name}: youtube не пробился")
            self._tune_i += 1
            self._tune_step()

    def _probe_tls(self, host):
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((host, 443), timeout=4) as s:
                with ctx.wrap_socket(s, server_hostname=host) as ss:
                    ss.do_handshake()
                    return True
        except Exception:
            return False

    def _spawn_success(self, msg):
        threading.Thread(target=self._read_engine, args=(self._proc,), daemon=True).start()
        self.is_running = True
        self.start_time = time.time()
        self.progress.set(1)
        self._refresh_status_colors()
        self._refresh_start_button()
        SoundManager.click(up=True)
        self.log(msg)
        self._tick_timer()
        self._pulse()

    def _start_real(self, engine):
        args = self._build_command()
        dll = os.path.join(os.path.dirname(engine), "WinDivert.dll")
        if not os.path.exists(dll):
            self.log("❌ Рядом с движком нет WinDivert.dll")
            return
        wl = self._read_whitelist()
        if wl:
            self.log(f"🛡️ Белый список активен ({len(wl)} доменов)")
        self.log("Команда: " + os.path.basename(engine) + " " + " ".join(args))
        try:
            self._proc = subprocess.Popen(
                [engine] + args,
                cwd=os.path.dirname(engine),
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW)
            self._proc_is_bat = False
        except Exception as e:
            self.log(f"❌ Не удалось запустить движок: {e}")
            return
        self._spawn_success(f"🟢 {os.path.basename(engine)} запущен, PID {self._proc.pid}")

    def _start_bat(self, bat, quiet=False):
        if not quiet:
            self.log("Команда: cmd /c " + os.path.basename(bat))
        try:
            self._proc = subprocess.Popen(
                ["cmd", "/c", bat],
                cwd=self._bundle,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW)
            self._proc_is_bat = True
        except Exception as e:
            self.log(f"❌ Не удалось запустить {os.path.basename(bat)}: {e}")
            return
        self._hide_zapret_consoles()
        self._spawn_success(f"🟢 Запущен пресет: {os.path.basename(bat)}")

    def _hide_zapret_consoles(self):
        if sys.platform != "win32":
            return
        def work():
            try:
                from ctypes import wintypes
                user32 = ctypes.windll.user32
                proc_type = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
                for _ in range(12):
                    found = []
                    def cb(hwnd, lparam):
                        if user32.IsWindowVisible(hwnd):
                            cbuf = ctypes.create_unicode_buffer(256)
                            user32.GetClassNameW(hwnd, cbuf, 256)
                            if cbuf.value == "ConsoleWindowClass":
                                tbuf = ctypes.create_unicode_buffer(512)
                                user32.GetWindowTextW(hwnd, tbuf, 512)
                                if tbuf.value.lower().startswith("zapret"):
                                    found.append(hwnd)
                        return True
                    user32.EnumWindows(proc_type(cb), 0)
                    for h in found:
                        user32.ShowWindow(h, 0)
                    if found:
                        self.after(0, lambda: self.log("🙈 Консоль zapret спрятана"))
                        return
                    time.sleep(0.6)
            except Exception:
                pass
        threading.Thread(target=work, daemon=True).start()

    def _read_engine(self, proc):
        first_line = None
        try:
            for raw in iter(proc.stdout.readline, b""):
                line = raw.decode("utf-8", errors="replace").rstrip()
                if line:
                    if first_line is None:
                        first_line = line
                    self.log("zapret: " + line)
        except Exception:
            pass
        code = proc.poll()
        if code is None:
            code = proc.wait()
        self.after(0, lambda c=code, f=first_line: self._engine_died(c, f))

    def _engine_died(self, code, first_line=None):
        if not self.is_running:
            return
        self.is_running = False
        self._proc = None
        self._cancel_job("_timer_job")
        self._cancel_job("_pulse_job")
        self.timer_label.configure(text="Время работы: 00:00:00")
        self.progress.set(0)
        self._refresh_status_colors()
        self._refresh_start_button()

        if self._tuning:
            self.log(f"⚠️ Пресет завершился (код {code}), пропускаю")
            self._tune_i += 1
            self._tune_step()
            return

        self.log(f"⚠️ Движок завершился (код {code}).")
        if first_line:
            self.log("❌ Первая строка: " + first_line[:220])

        if code == 1 and self._fb < 2:
            cur = self.strategy_menu.get()
            order = []
            if "📦 general" in self._bat_map and cur != "📦 general":
                order.append("📦 general")
            if cur != "🧯 Безопасный минимум":
                order.append("🧯 Безопасный минимум")
            if self._fb < len(order):
                pick = order[self._fb]
                self._fb += 1
                self.strategy_menu.set(pick)
                self.save_settings()
                self.log(f"🔄 Переключение на: {pick}")
                if pick in self._bat_map:
                    self._start_bat(self._bat_map[pick])
                else:
                    engine = self._find_winws()
                    if engine:
                        self._start_real(engine)

    def _stop_engine(self):
        if self._proc and self._proc.poll() is None:
            try:
                if self._proc_is_bat:
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(self._proc.pid)],
                                   creationflags=subprocess.CREATE_NO_WINDOW,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    self._proc.kill()
                self._proc.wait(timeout=3)
            except Exception:
                pass
            self.log("⏹ Движок остановлен")
        self._proc = None
        for img in ("winws2.exe", "winws.exe"):
            try:
                subprocess.run(["taskkill", "/F", "/IM", img],
                               creationflags=subprocess.CREATE_NO_WINDOW,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass

    def _start_demo(self):
        self.is_starting = True
        self.start_btn.configure(state="disabled")
        self._refresh_status_colors()
        SoundManager.click(up=True)
        steps = ["Проверка прав…", "Поиск WinDivert…", "Загрузка списков…",
                 "Применение стратегий…", "Запуск…"]
        self.progress.set(0)
        for i, step in enumerate(steps):
            job = self.after(260 * (i + 1), lambda s=step, k=i: self._start_step(s, k, len(steps)))
            self._seq_jobs.append(job)

    def _start_step(self, text, index, total):
        self.log(text)
        self.progress.set((index + 1) / total)
        if index == total - 1:
            self.after(220, self._finish_start)

    def _finish_start(self):
        self.is_starting = False
        self.is_running = True
        self.start_time = time.time()
        self.start_btn.configure(state="normal")
        self._refresh_status_colors()
        self._refresh_start_button()
        self.log("🟢 Демо запущено")
        self._tick_timer()
        self._pulse()

    def _tick_timer(self):
        if not self.is_running:
            return
        e = int(time.time() - self.start_time)
        self.timer_label.configure(
            text=f"Время работы: {e // 3600:02d}:{e % 3600 // 60:02d}:{e % 60:02d}")
        self._timer_job = self.after(1000, self._tick_timer)

    def _pulse(self):
        if not self.is_running:
            return
        t = self.theme_manager.theme()
        self._pulse_on = not self._pulse_on
        self.status_label.configure(text_color=t["success"] if self._pulse_on else t["dim"])
        self._pulse_job = self.after(650, self._pulse)

    def _cancel_job(self, attr):
        job = getattr(self, attr, None)
        if job:
            try:
                self.after_cancel(job)
            except Exception:
                pass
            setattr(self, attr, None)

    def test_connection(self, host):
        self.log(f"Тест подключения к {host}…")
        def check():
            try:
                socket.setdefaulttimeout(3)
                start = time.time()
                socket.getaddrinfo(host, 443)
                ms = int((time.time() - start) * 1000)
                self.log(f"✅ {host} доступен ({ms} мс)")
            except Exception as e:
                self.log(f"❌ {host} недоступен: {e}")
        threading.Thread(target=check, daemon=True).start()

    def on_strategy_change(self, choice):
        self.save_settings()
        self.log(f"🎯 Стратегия: {choice}")

    def apply_preset(self, names, title):
        for cb in self.services.values():
            cb.deselect()
        for n in names:
            if n in self.services:
                self.services[n].select()
        self.save_settings()
        SoundManager.click()
        self.log(f"⚡ Пресет: {title}")
        self.tabview.set("Сервисы")

    def apply_services_config(self):
        selected = [n for n, cb in self.services.items() if cb.get()]
        if not selected:
            self.log("⚠️ Не выбрано ни одного сервиса")
            return
        self.save_settings()
        SoundManager.click()
        self.log(f"💾 Конфиг: {', '.join(selected)}")

    def _restore_services(self):
        for name, on in self.settings.get("services", {}).items():
            if name in self.services:
                self.services[name].select() if on else self.services[name].deselect()

    def on_theme_change(self, choice):
        self.theme_manager.apply_theme(choice)
        self.log(f"🎨 Тема: {choice}")

    def toggle_sound(self):
        SoundManager.enabled = not SoundManager.enabled
        self._refresh_sound_button()
        self.save_settings()
        if SoundManager.enabled:
            SoundManager.click()
        self.log("🔊 Звук включён" if SoundManager.enabled else "🔇 Звук выключен")

    def _refresh_sound_button(self):
        t = self.theme_manager.theme()
        if SoundManager.enabled:
            self.sound_btn.configure(text="🔊 Звук", fg_color=t["accent"],
                                     hover_color=t["accent_hover"], text_color=t["on_accent"])
        else:
            self.sound_btn.configure(text="🔇 Тихо", fg_color=t["surface2"],
                                     hover_color=t["border"], text_color=t["dim"])

    def _startup_bat_path(self):
        appdata = os.environ.get("APPDATA", "")
        return os.path.join(appdata, "Microsoft", "Windows", "Start Menu",
                            "Programs", "Startup", "ZapretGUI.bat")

    def _refresh_autostart_text(self):
        on = os.path.exists(self._startup_bat_path())
        self.autostart_btn.configure(
            text="🚀 Убрать из автозагрузки" if on else "🚀 Добавить в автозагрузку")

    def toggle_autostart(self):
        path = self._startup_bat_path()
        try:
            if os.path.exists(path):
                os.remove(path)
                self.log("🚀 Убрано из автозагрузки")
            else:
                exe = os.path.join(BASE_DIR, "ZapretGUI.exe")
                target = exe if os.path.exists(exe) else os.path.join(BASE_DIR, "start_admin.bat")
                content = f'@echo off\nstart "" "{target}"\n'
                with open(path, "w", encoding="utf-8") as f:
                    f.write(content)
                self.log("🚀 Добавлено в автозагрузку")
        except Exception as e:
            self.log(f"❌ Автозагрузка: {e}")
        self._refresh_autostart_text()

    def check_zapret_files(self):
        self._winws = None
        engine = self._find_winws()
        if not engine:
            self.log("ℹ️ движок не найден")
            self._refresh_engine_hint()
            return
        folder = os.path.dirname(engine)
        need = ["WinDivert.dll", "WinDivert64.sys"]
        have = [f for f in need if os.path.exists(os.path.join(folder, f))]
        self.log(f"✅ движок: {os.path.relpath(engine, BASE_DIR)}")
        self.log("✅ " + ", ".join(have) if len(have) == len(need)
                 else f"⚠️ Не хватает: {', '.join(f for f in need if f not in have)}")
        self.log(f"📦 Пресетов: {len(self._bat_map)}")
        self._refresh_engine_hint()

    def export_settings(self):
        path = filedialog.asksaveasfilename(defaultextension=".json",
                                            initialfile="zapret_settings.json",
                                            filetypes=[("JSON", "*.json")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self._collect_settings(), f, ensure_ascii=False, indent=2)
            self.log(f"💾 Экспортировано: {path}")
        except Exception as e:
            self.log(f"❌ Экспорт: {e}")

    def import_settings(self):
        path = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.settings = data
            SoundManager.enabled = data.get("sound", True)
            self.theme_manager.apply_theme(data.get("theme", "Modern Dark"), play_sound=False)
            self.theme_menu.set(self.theme_manager.current_theme)
            self._refresh_engine_hint()
            self.strategy_menu.set(data.get("strategy", "🌐 Универсальный"))
            self._restore_services()
            self._refresh_sound_button()
            self.log("✅ Настройки импортированы")
        except Exception as e:
            self.log(f"❌ Импорт: {e}")

    def reset_settings(self):
        for cb in self.services.values():
            cb.deselect()
        SoundManager.enabled = True
        self.theme_manager.apply_theme("Modern Dark", play_sound=False)
        self.theme_menu.set("Modern Dark")
        self._refresh_engine_hint()
        self.strategy_menu.set("🌐 Универсальный")
        self._refresh_sound_button()
        self.save_settings()
        self.log("🗑️ Настройки сброшены")

    def open_egg(self):
        if self._egg is not None and self._egg.winfo_exists():
            self._egg.focus()
            return
        self._egg = CactusPopup(self)
        self.log("🌵 Привет от catcus!")

    def _is_admin(self):
        try:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False

    def _set_icon(self):
        try:
            self.iconbitmap(ICON_PATH)
        except Exception:
            pass

    def _collect_settings(self):
        return {"theme": self.theme_manager.current_theme,
                "sound": SoundManager.enabled,
                "strategy": self.strategy_menu.get(),
                "services": {n: bool(cb.get()) for n, cb in self.services.items()}}

    def save_settings(self):
        try:
            with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
                json.dump(self._collect_settings(), f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _load_settings(self):
        try:
            if os.path.exists(SETTINGS_PATH):
                with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return {}

    def log(self, message):
        if threading.current_thread() is not threading.main_thread():
            self.after(0, lambda: self.log(message))
            return
        try:
            self.log_text.configure(state="normal")
            self.log_text.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}] {message}\n")
            self.log_text.see("end")
            self.log_text.configure(state="disabled")
        except Exception:
            pass

    # ========== ЗАКРЫТИЕ / ТРЕЙ ==========
    def _on_close_to_tray(self):
        if self._tray_ready and self._tray_icon:
            self._hide_to_tray()
            self.log("📌 Окно свёрнуто в трей. Правый клик по иконке — меню")
        else:
            if self._tray_ready:
                self._hide_to_tray()
            else:
                self._on_close()

    def _on_close(self):
        self.is_running = False
        self._tuning = False
        self._stop_engine()
        self._cancel_job("_timer_job")
        self._cancel_job("_pulse_job")
        self._cancel_job("_tune_job")
        if self._tray_icon:
            try:
                self._tray_icon.stop()
            except Exception:
                pass
        for job in self._seq_jobs:
            try:
                self.after_cancel(job)
            except Exception:
                pass
        self.save_settings()
        self.destroy()


if __name__ == "__main__":
    app = ZapretApp()
    app.mainloop()