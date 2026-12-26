"""The pixel-themed settings panel (tkinter)."""
import tkinter as tk
from tkinter import messagebox

from . import autostart, hooks, settings as store
from .kinds import KINDS

BG, FG, ACCENT = "#2b1b17", "#ffe9c2", "#f08034"
FONT = ("Consolas", 11, "bold")


class SettingsWindow:
    def __init__(self, root, config, on_test):
        self.root, self.config, self.on_test = root, config, on_test
        self.window = None

    def open(self):
        if self.window and self.window.winfo_exists():
            self.window.deiconify()
            self.window.lift()
            return
        win = self.window = tk.Toplevel(self.root, bg=BG, padx=20, pady=14)
        win.title("Claude Buddy")
        win.resizable(False, False)
        self.enabled = tk.BooleanVar(win, self.config.enabled)
        self.sound = tk.BooleanVar(win, self.config.sound)
        self.volume = tk.IntVar(win, round(self.config.volume * 100))
        self.duration = tk.DoubleVar(win, self.config.duration)
        self.startup = tk.BooleanVar(win, autostart.is_enabled())

        tk.Label(win, text="★ CLAUDE BUDDY ★", bg=BG, fg=ACCENT,
                 font=("Consolas", 16, "bold")).pack(pady=(0, 10))
        self._check(win, "Bildirimler açık", self.enabled, self._apply)
        self._check(win, "Ses açık", self.sound, self._apply)
        self._scale(win, "Ses seviyesi", self.volume, 0, 100, 5)
        self._scale(win, "Animasyon süresi (sn)", self.duration, 2.5, 8, 0.5)
        self._check(win, "Windows ile başlat", self.startup, self._startup)
        tk.Label(win, text="▶ TEST ET", bg=BG, fg=FG, font=FONT).pack(pady=(6, 0))
        grid = tk.Frame(win, bg=BG)
        grid.pack(fill="x")
        for n, (kind, (_, label)) in enumerate(KINDS.items()):
            tk.Button(grid, text=label, command=lambda k=kind: self._test(k),
                      bg=ACCENT, fg=BG, activebackground="#ffd642", bd=3,
                      font=FONT).grid(row=n // 2, column=n % 2,
                                      sticky="ew", padx=2, pady=2)
        grid.columnconfigure((0, 1), weight=1)
        self._button(win, "Claude Code'a bağla", lambda: self._hook(True))
        self._button(win, "Bağlantıyı kaldır", lambda: self._hook(False))

    def _check(self, win, text, var, command):
        tk.Checkbutton(win, text=text, variable=var, command=command, bg=BG,
                       fg=FG, selectcolor=BG, activebackground=BG,
                       activeforeground=FG, font=FONT).pack(anchor="w")

    def _scale(self, win, text, var, low, high, step):
        scale = tk.Scale(win, label=text, variable=var, from_=low, to=high,
                         resolution=step, orient="horizontal", length=240,
                         bg=BG, fg=FG, troughcolor="#5a3a2e",
                         highlightthickness=0, font=FONT)
        scale.pack(fill="x", pady=4)
        scale.bind("<ButtonRelease-1>", lambda _e: self._apply())
        scale.bind("<KeyRelease>", lambda _e: self._apply())

    def _button(self, win, text, command):
        tk.Button(win, text=text, command=command, bg=ACCENT, fg=BG,
                  activebackground="#ffd642", relief="raised", bd=3,
                  font=FONT).pack(fill="x", pady=3)

    def _apply(self):
        self.config.enabled = self.enabled.get()
        self.config.sound = self.sound.get()
        self.config.volume = self.volume.get() / 100
        self.config.duration = self.duration.get()
        store.save(self.config)

    def _test(self, kind):
        self._apply()
        self.on_test(kind)

    def _startup(self):
        try:
            autostart.set_enabled(self.startup.get())
        except OSError as error:
            messagebox.showerror("Claude Buddy", str(error), parent=self.window)

    def _hook(self, install):
        try:
            path = hooks.update(install)
        except (OSError, ValueError, AttributeError) as error:
            messagebox.showerror("Claude Buddy",
                                 "settings.json değiştirilemedi:\n%s" % error,
                                 parent=self.window)
            return
        messagebox.showinfo(
            "Claude Buddy",
            ("Bağlandı." if install else "Bağlantı kaldırıldı.")
            + "\n%s\n\nClaude Code'u yeniden başlat." % path,
            parent=self.window)
