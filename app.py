"""
Bluff - show a custom "Playing a game" status on your Discord profile.

Uses only Discord's local Rich Presence (IPC) through pypresence.
No tokens, no passwords, nothing leaves your PC except an optional public
download of Discord's list of known game application IDs.
"""
import asyncio
import colorsys
import hashlib
import json
import os
import queue
import re
import sys
import threading
import time
import urllib.request

import customtkinter as ctk
from pypresence import Presence

from games_list import GAMES

try:  # optional: system tray
    import pystray
    from PIL import Image, ImageDraw, ImageFont
    TRAY_OK = True
except Exception:  # pragma: no cover
    TRAY_OK = False

# ----------------------------------------------------------------- paths ----
APP_DIR = (os.path.dirname(sys.executable) if getattr(sys, "frozen", False)
           else os.path.dirname(os.path.abspath(__file__)))
GAMES_FILE = os.path.join(APP_DIR, "games.json")
SETTINGS_FILE = os.path.join(APP_DIR, "settings.json")
CACHE_FILE = os.path.join(APP_DIR, "detectable_cache.json")
DETECTABLE_URL = "https://discord.com/api/v10/applications/detectable"

# ---------------------------------------------------------------- colors ----
BG = "#1E1F22"
PANEL = "#2B2D31"
INPUT = "#1E1F22"
ITEM_HOVER = "#35373C"
BLURPLE = "#5865F2"
BLURPLE_H = "#4752C4"
GREEN = "#23A55A"
GREEN_H = "#1A8748"
RED = "#DA373C"
RED_H = "#B82C30"
YELLOW = "#F0B232"
TEXT = "#F2F3F5"
MUTED = "#B5BAC1"
DIM = "#80848E"
FONT = "Segoe UI"
MAX_SHOWN = 60


# --------------------------------------------------------------- helpers ----
def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except OSError:
        pass


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def color_for(name):
    h = int(hashlib.md5(name.encode("utf-8")).hexdigest()[:6], 16) % 360
    r, g, b = colorsys.hsv_to_rgb(h / 360, 0.55, 0.78)
    return "#%02X%02X%02X" % (int(r * 255), int(g * 255), int(b * 255))


def fmt_elapsed(sec):
    sec = int(sec)
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def clean_text(s):
    s = s.strip()[:128]
    return s + " " if len(s) == 1 else s  # Discord rejects 1-char strings


def explain(exc):
    """Turn an exception into (kind, friendly message). kind: retry | fatal."""
    n = type(exc).__name__
    if n == "DiscordNotFound":
        return "retry", "Discord isn't open. Start the Discord desktop app - I'll keep trying."
    if n == "InvalidID":
        return "fatal", "Discord rejected that Application ID. Check games.json or the Custom Application ID box."
    if n in ("PipeClosed", "InvalidPipe", "ConnectionTimeout", "ResponseTimeout") or isinstance(exc, OSError):
        return "retry", "Lost connection to Discord. Reconnecting..."
    return "retry", f"Discord error ({n}). Retrying..."


# ------------------------------------------------------ game ID resolver ----
class IdResolver:
    """Maps game names to Discord application IDs using Discord's public
    'detectable applications' list (cached locally)."""

    def __init__(self):
        self.index = {}
        self._build(load_json(CACHE_FILE, []))

    def _build(self, apps):
        idx = {}
        for a in apps:
            for n in [a.get("name", "")] + list(a.get("aliases") or []):
                if n and norm(n) not in idx:
                    idx[norm(n)] = str(a.get("id", ""))
        self.index = idx

    def refresh(self):
        req = urllib.request.Request(DETECTABLE_URL, headers={"User-Agent": "Mozilla/5.0 Bluff"})
        with urllib.request.urlopen(req, timeout=25) as r:
            apps = json.load(r)
        slim = [{"id": a["id"], "name": a["name"], "aliases": a.get("aliases", [])}
                for a in apps if "id" in a and "name" in a]
        save_json(CACHE_FILE, slim)
        self._build(slim)
        return len(slim)

    def lookup(self, name):
        return self.index.get(norm(name))

    @property
    def empty(self):
        return not self.index


# -------------------------------------------------------- Rich Presence -----
class RPCWorker:
    """Runs pypresence on its own thread; reconnects automatically."""

    def __init__(self, report):
        self.report = report  # report(kind, message)
        self.thread = None
        self.stop_evt = threading.Event()
        self.wake = threading.Event()
        self.payload = None

    def start(self, payload):
        self.stop()
        self.payload = payload
        self.stop_evt = threading.Event()
        self.wake = threading.Event()
        self.thread = threading.Thread(target=self._run, args=(self.stop_evt, self.wake), daemon=True)
        self.thread.start()

    def update(self, payload):
        self.payload = payload
        self.wake.set()

    def stop(self):
        if self.thread and self.thread.is_alive():
            self.stop_evt.set()
            self.wake.set()
            self.thread.join(timeout=3)
        self.thread = None

    @staticmethod
    def _close(rpc):
        for fn in (rpc.clear, rpc.close):
            try:
                fn()
            except Exception:
                pass

    def _run(self, stop, wake):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        rpc, cur_id = None, None
        try:
            while not stop.is_set():
                p = dict(self.payload)
                try:
                    if rpc is not None and cur_id != p["client_id"]:
                        self._close(rpc)
                        rpc = None
                    if rpc is None:
                        self.report("connecting", "Connecting to Discord...")
                        rpc = Presence(p["client_id"], loop=loop)
                        rpc.connect()
                        cur_id = p["client_id"]
                    kwargs = {"start": p["start"]}
                    if p["details"]:
                        kwargs["details"] = p["details"]
                    if p["state"]:
                        kwargs["state"] = p["state"]
                    rpc.update(**kwargs)
                    self.report("running", p["name"])
                    wake.wait(15)  # heartbeat; also wakes on live edits
                    wake.clear()
                except Exception as exc:  # noqa: BLE001
                    kind, msg = explain(exc)
                    if rpc is not None:
                        self._close(rpc)
                        rpc = None
                    if kind == "fatal":
                        self.report("fatal", msg)
                        return
                    self.report("retry", msg)
                    stop.wait(5)
        finally:
            if rpc is not None:
                self._close(rpc)
            loop.close()


# ------------------------------------------------------------------ GUI -----
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        self.title("Bluff")
        self.geometry("940x640")
        self.minsize(840, 580)
        self.configure(fg_color=BG)

        self.settings = load_json(SETTINGS_FILE, {})
        self.user_games = self._load_user_games()
        self.resolver = IdResolver()
        self.q = queue.Queue()
        self.worker = RPCWorker(lambda k, m: self.q.put((k, m)))
        self.running = False
        self.start_ts = None
        self.applied_minutes = None
        self.tray = None
        self.selected = self.settings.get("game")
        self.buttons = {}
        self._timers = {}

        self._build_ui()
        self.rebuild_list()
        self.update_preview()
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.bind("<Unmap>", self._on_unmap)
        self.after(200, self._poll)
        self.after(1000, self._tick)
        if self.resolver.empty:
            self.set_status("Downloading game IDs from Discord's public list...", YELLOW)
            self.refresh_ids()

    # -- data ---------------------------------------------------------------
    def _load_user_games(self):
        data = load_json(GAMES_FILE, None)
        if not isinstance(data, dict):
            data = {"_help": "Add games as \"Game Name\": \"application id\". "
                             "Leave the id empty (\"\") to auto-detect it."}
            save_json(GAMES_FILE, data)
        return {k: str(v).strip() for k, v in data.items() if not k.startswith("_")}

    def _save_user_games(self):
        data = load_json(GAMES_FILE, {})
        help_text = data.get("_help") if isinstance(data, dict) else None
        out = {"_help": help_text} if help_text else {}
        out.update(self.user_games)
        save_json(GAMES_FILE, out)

    def all_games(self):
        seen, out = set(), []
        for n in list(self.user_games) + GAMES:
            if n.lower() not in seen:
                seen.add(n.lower())
                out.append(n)
        return out

    def resolve_id(self, name):
        return self.user_games.get(name) or self.resolver.lookup(name)

    def refresh_ids(self):
        def job():
            try:
                n = self.resolver.refresh()
                self.q.put(("ids_ready", f"Loaded {n} game IDs from Discord."))
            except Exception:  # noqa: BLE001
                self.q.put(("ids_fail", "Couldn't download game IDs (offline?). Using cached / games.json IDs."))
        threading.Thread(target=job, daemon=True).start()

    # -- UI -----------------------------------------------------------------
    def _build_ui(self):
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # LEFT
        left = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=16, width=350)
        left.grid(row=0, column=0, sticky="nsew", padx=(16, 8), pady=16)
        left.grid_propagate(False)
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(left, text="Choose a game", font=(FONT, 20, "bold"), text_color=TEXT
                     ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 8))
        self.var_search = ctk.StringVar()
        ctk.CTkEntry(left, textvariable=self.var_search, placeholder_text="Search games...",
                     height=38, corner_radius=10, fg_color=INPUT, border_width=0, font=(FONT, 13)
                     ).grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 8))
        self.var_search.trace_add("write", lambda *_: self._debounce("search", 180, self.rebuild_list))

        self.list = ctk.CTkScrollableFrame(left, fg_color="transparent")
        self.list.grid(row=2, column=0, sticky="nsew", padx=6)

        self.footer = ctk.CTkLabel(left, text="", font=(FONT, 11), text_color=DIM)
        self.footer.grid(row=3, column=0, sticky="w", padx=18, pady=(6, 2))

        btns = ctk.CTkFrame(left, fg_color="transparent")
        btns.grid(row=4, column=0, sticky="ew", padx=14, pady=(2, 14))
        btns.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkButton(btns, text="+ Add game", height=32, corner_radius=8, fg_color=ITEM_HOVER,
                      hover_color="#404249", command=self.add_game).grid(row=0, column=0, sticky="ew", padx=(0, 4))
        ctk.CTkButton(btns, text="Refresh IDs", height=32, corner_radius=8, fg_color=ITEM_HOVER,
                      hover_color="#404249", command=self._manual_refresh).grid(row=0, column=1, sticky="ew", padx=(4, 0))

        # RIGHT
        right = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=16)
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 16), pady=16)

        ctk.CTkLabel(right, text="Preview", font=(FONT, 20, "bold"), text_color=TEXT
                     ).pack(anchor="w", padx=20, pady=(16, 8))

        card = ctk.CTkFrame(right, fg_color=BG, corner_radius=14)
        card.pack(fill="x", padx=20, pady=(0, 10))
        ctk.CTkLabel(card, text="PLAYING A GAME", font=(FONT, 11, "bold"), text_color=MUTED
                     ).pack(anchor="w", padx=16, pady=(14, 8))
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(0, 14))
        self.icon = ctk.CTkLabel(row, text="?", width=74, height=74, corner_radius=14, fg_color=BLURPLE,
                                 font=(FONT, 32, "bold"), text_color="white")
        self.icon.pack(side="left")
        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left", padx=14, fill="x", expand=True)
        self.p_name = ctk.CTkLabel(info, text="", font=(FONT, 16, "bold"), text_color=TEXT,
                                   anchor="w", justify="left", wraplength=330)
        self.p_name.pack(anchor="w")
        self.p_details = ctk.CTkLabel(info, text="", font=(FONT, 12), text_color="#DBDEE1",
                                      anchor="w", justify="left", wraplength=330)
        self.p_details.pack(anchor="w")
        self.p_state = ctk.CTkLabel(info, text="", font=(FONT, 12), text_color=MUTED,
                                    anchor="w", justify="left", wraplength=330)
        self.p_state.pack(anchor="w")
        self.p_time = ctk.CTkLabel(info, text="", font=(FONT, 12), text_color=GREEN, anchor="w")
        self.p_time.pack(anchor="w")

        s = self.settings
        self.var_details = ctk.StringVar(value=s.get("details", ""))
        self.var_state = ctk.StringVar(value=s.get("state", ""))
        self.var_minutes = ctk.StringVar(value=str(s.get("minutes", "0")))
        self.var_appid = ctk.StringVar(value=s.get("app_id", ""))
        self.var_tray = ctk.BooleanVar(value=bool(s.get("tray", False)) and TRAY_OK)

        self._field(right, "Details (optional)", self.var_details, "e.g. Ranked match")
        self._field(right, "State (optional)", self.var_state, "e.g. In a lobby")
        self._field(right, "Played for (minutes)", self.var_minutes, "0")
        self._field(right, "Custom Application ID (optional)", self.var_appid,
                    "Paste your own Discord application ID")

        for v in (self.var_details, self.var_state, self.var_minutes, self.var_appid):
            v.trace_add("write", lambda *_: self._on_field_change())

        self.btn = ctk.CTkButton(right, text="Start status", height=52, corner_radius=12,
                                 font=(FONT, 16, "bold"), fg_color=GREEN, hover_color=GREEN_H,
                                 command=self.toggle)
        self.btn.pack(fill="x", padx=20, pady=(18, 6))
        self.status = ctk.CTkLabel(right, text="Idle", font=(FONT, 12), text_color=MUTED,
                                   wraplength=480, justify="left")
        self.status.pack(anchor="w", padx=22)

        tray_cb = ctk.CTkCheckBox(right, text="Minimize to system tray", variable=self.var_tray,
                                  fg_color=BLURPLE, hover_color=BLURPLE_H, font=(FONT, 12),
                                  text_color=MUTED, command=self._schedule_save)
        tray_cb.pack(anchor="w", padx=22, pady=(14, 0))
        if not TRAY_OK:
            tray_cb.configure(state="disabled", text="Minimize to system tray (install pystray + Pillow)")

    @staticmethod
    def _field(parent, label, var, placeholder):
        ctk.CTkLabel(parent, text=label, font=(FONT, 12, "bold"), text_color=MUTED
                     ).pack(anchor="w", padx=22, pady=(8, 3))
        ctk.CTkEntry(parent, textvariable=var, placeholder_text=placeholder, height=38,
                     corner_radius=10, fg_color=INPUT, border_width=0, font=(FONT, 13)
                     ).pack(fill="x", padx=20)

    def _debounce(self, key, ms, fn):
        if key in self._timers:
            try:
                self.after_cancel(self._timers[key])
            except Exception:
                pass
        self._timers[key] = self.after(ms, fn)

    # -- list ---------------------------------------------------------------
    def rebuild_list(self):
        q = self.var_search.get().strip().lower()
        names = self.all_games()
        if q:
            starts = [n for n in names if n.lower().startswith(q)]
            rest = [n for n in names if q in n.lower() and n not in starts]
            matches = starts + rest
        else:
            matches = names
        shown = matches[:MAX_SHOWN]

        for b in self.buttons.values():
            b.destroy()
        self.buttons = {}
        for n in shown:
            sel = n == self.selected
            b = ctk.CTkButton(
                self.list, text=n, anchor="w", height=34, corner_radius=8, font=(FONT, 13),
                fg_color=BLURPLE if sel else "transparent",
                hover_color=BLURPLE_H if sel else ITEM_HOVER,
                text_color=TEXT if self.resolve_id(n) else DIM,
                command=lambda n=n: self.select(n))
            b.pack(fill="x", pady=1, padx=2)
            self.buttons[n] = b
        try:
            self.list._parent_canvas.yview_moveto(0)
        except Exception:
            pass
        self.footer.configure(text=f"{len(names)} games - showing {len(shown)} (type to narrow)")

    def select(self, name):
        old = self.selected
        self.selected = name
        if old in self.buttons:
            self.buttons[old].configure(fg_color="transparent", hover_color=ITEM_HOVER)
        if name in self.buttons:
            self.buttons[name].configure(fg_color=BLURPLE, hover_color=BLURPLE_H)
        self.update_preview()
        self._schedule_save()
        self._schedule_push()

    def add_game(self):
        name = ctk.CTkInputDialog(text="Game name to show on your profile:", title="Add game").get_input()
        if not name or not name.strip():
            return
        name = name.strip()
        cid = ctk.CTkInputDialog(
            text="Discord Application ID for it\n(leave empty to auto-detect from Discord's list):",
            title="Application ID").get_input()
        self.user_games[name] = (cid or "").strip()
        self._save_user_games()
        self.var_search.set("")
        self.selected = name
        self.rebuild_list()
        self.update_preview()
        self._schedule_save()

    def _manual_refresh(self):
        self.set_status("Downloading game IDs from Discord's public list...", YELLOW)
        self.refresh_ids()

    # -- preview ------------------------------------------------------------
    def _minutes(self):
        try:
            return max(0.0, min(float(self.var_minutes.get().strip() or 0), 525600.0))
        except ValueError:
            return None

    def update_preview(self):
        if self.selected:
            self.p_name.configure(text=self.selected)
            self.icon.configure(text=self.selected[0].upper(), fg_color=color_for(self.selected))
        else:
            self.p_name.configure(text="No game selected")
            self.icon.configure(text="?", fg_color=BLURPLE)
        self.p_details.configure(text=self.var_details.get().strip())
        self.p_state.configure(text=self.var_state.get().strip())
        self._update_time()

    def _update_time(self):
        if self.running and self.start_ts:
            sec = time.time() - self.start_ts
        else:
            sec = (self._minutes() or 0) * 60
        self.p_time.configure(text=f"{fmt_elapsed(sec)} elapsed")

    def _tick(self):
        self._update_time()
        self.after(1000, self._tick)

    def _on_field_change(self):
        self.update_preview()
        self._schedule_save()
        self._schedule_push()

    # -- status / start / stop ---------------------------------------------
    def set_status(self, text, color=MUTED):
        self.status.configure(text=text, text_color=color)

    def set_button(self):
        if self.running:
            self.btn.configure(text="Stop status", fg_color=RED, hover_color=RED_H)
        else:
            self.btn.configure(text="Start status", fg_color=GREEN, hover_color=GREEN_H)

    def build_payload(self, reset_timer):
        name = self.selected
        if not name:
            return None, "Pick a game first."
        cid = self.var_appid.get().strip() or self.resolve_id(name)
        if not cid:
            return None, (f"No Discord Application ID known for \"{name}\". Paste one in "
                          "Custom Application ID, or add it to games.json.")
        if not cid.isdigit():
            return None, "Application IDs are numbers only (about 18 digits)."
        mins = self._minutes()
        if mins is None:
            return None, "\"Played for\" must be a number of minutes."
        if reset_timer or self.start_ts is None or mins != self.applied_minutes:
            self.start_ts = int(time.time() - mins * 60)
            self.applied_minutes = mins
        return {"client_id": cid, "name": name, "start": self.start_ts,
                "details": clean_text(self.var_details.get()),
                "state": clean_text(self.var_state.get())}, None

    def toggle(self):
        if self.running:
            self.stop_status()
            return
        payload, err = self.build_payload(reset_timer=True)
        if err:
            self.set_status(err, RED)
            return
        self.running = True
        self.set_button()
        self.set_status("Connecting to Discord...", YELLOW)
        self.worker.start(payload)

    def stop_status(self):
        self.worker.stop()
        self.running = False
        self.start_ts = None
        self.set_button()
        self.set_status("Idle", MUTED)
        self._update_time()

    def _schedule_push(self):
        if self.running:
            self._debounce("push", 800, self._push_live)

    def _push_live(self):
        if not self.running:
            return
        payload, err = self.build_payload(reset_timer=False)
        if err:
            self.set_status(err, RED)
            return
        self.worker.update(payload)

    def _poll(self):
        try:
            while True:
                kind, msg = self.q.get_nowait()
                if kind == "running" and self.running:
                    self.set_status(f"Running: {msg}", GREEN)
                elif kind in ("connecting", "retry") and self.running:
                    self.set_status(msg, YELLOW)
                elif kind == "fatal":
                    self.running = False
                    self.start_ts = None
                    self.set_button()
                    self.set_status(msg, RED)
                elif kind == "ids_ready":
                    self.rebuild_list()
                    if not self.running:
                        self.set_status(msg, MUTED)
                elif kind == "ids_fail" and not self.running:
                    self.set_status(msg, YELLOW)
        except queue.Empty:
            pass
        self.after(200, self._poll)

    # -- settings -----------------------------------------------------------
    def _schedule_save(self):
        self._debounce("save", 500, self.save_settings)

    def save_settings(self):
        save_json(SETTINGS_FILE, {
            "game": self.selected,
            "details": self.var_details.get(),
            "state": self.var_state.get(),
            "minutes": self.var_minutes.get(),
            "app_id": self.var_appid.get(),
            "tray": bool(self.var_tray.get()),
        })

    # -- tray / closing -----------------------------------------------------
    def _tray_image(self):
        img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((2, 2, 62, 62), radius=16, fill=(88, 101, 242, 255))
        try:
            font = ImageFont.load_default(size=40)
        except TypeError:
            font = None
        d.text((32, 32), "B", fill="white", font=font, anchor="mm")
        return img

    def hide_to_tray(self):
        self.withdraw()
        if self.tray is None:
            menu = pystray.Menu(
                pystray.MenuItem("Open Bluff", lambda *_: self.after(0, self.show_window), default=True),
                pystray.MenuItem("Quit", lambda *_: self.after(0, self.quit_app)))
            self.tray = pystray.Icon("Bluff", self._tray_image(), "Bluff", menu)
            self.tray.run_detached()

    def show_window(self):
        if self.tray is not None:
            self.tray.stop()
            self.tray = None
        self.deiconify()
        self.lift()

    def _on_unmap(self, event):
        if (TRAY_OK and self.var_tray.get() and event.widget is self
                and self.state() == "iconic"):
            self.after(50, self.hide_to_tray)

    def on_close(self):
        if TRAY_OK and self.var_tray.get():
            self.hide_to_tray()
        else:
            self.quit_app()

    def quit_app(self):
        self.save_settings()
        self.worker.stop()
        if self.tray is not None:
            self.tray.stop()
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
