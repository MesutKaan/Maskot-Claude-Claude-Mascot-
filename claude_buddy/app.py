"""Glue: events come in on a queue, the Tk loop plays the animation."""
import queue
import time
import tkinter as tk

from . import animation, audio, events, overlay, settings, tray
from .kinds import FALLBACK, KINDS
from .ui import SettingsWindow


class App:
    def __init__(self, inbox):
        self.inbox = inbox
        self.config = settings.load()
        overlay.make_dpi_aware()
        self.root = tk.Tk()
        self.root.withdraw()
        self.overlay = overlay.Overlay(animation.WIDTH, animation.HEIGHT,
                                       overlay.screen_scale())
        self.panel = SettingsWindow(self.root, self.config,
                                    lambda kind: self.celebrate(force=True, kind=kind))
        self.started = None

    def run(self, open_settings=False):
        tray.start(self.inbox.put)
        if open_settings:
            self.panel.open()
        self._poll()
        try:
            self.root.mainloop()
        finally:
            tray.remove()

    def _poll(self):
        while not self.inbox.empty():
            event = self.inbox.get()
            if event.type == "quit":
                self.root.quit()
                return
            if event.type == "settings":
                self.panel.open()
            else:
                self.celebrate(event.message, event.type == "test",
                               event.kind)
        self.root.after(100, self._poll)

    def celebrate(self, message="", force=False, kind=""):
        # Events arriving mid-animation are merged into the current one.
        if self.started is not None or not (self.config.enabled or force):
            return
        self.kind = kind or ("code" if force else "")
        self.text = message or KINDS.get(self.kind, (FALLBACK,))[0]
        self.length = self.config.duration
        if self.config.sound:
            try:
                audio.play(self.config.volume, settings.data_dir())
            except (OSError, RuntimeError):
                pass  # no audio device: still show the buddy
        self.started = time.monotonic()
        self.overlay.draw(animation.render(0, self.length, self.text,
                                           self.kind))
        self.overlay.show()
        self._frame()

    def _frame(self):
        t = time.monotonic() - self.started
        if t >= self.length:
            self.overlay.hide()
            self.started = None
            return
        begin = time.monotonic()
        self.overlay.draw(animation.render(t, self.length, self.text,
                                           self.kind))
        spent = time.monotonic() - begin
        self.root.after(max(1, int((1 / animation.FPS - spent) * 1000)),
                        self._frame)


def main(open_settings=False):
    inbox = queue.Queue()
    try:
        server = events.serve(inbox.put)
    except OSError:
        # Already running (or port busy): just ask it to show the panel.
        events.send("settings")
        return
    try:
        App(inbox).run(open_settings)
    finally:
        server.shutdown()
