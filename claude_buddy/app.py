"""Glue: events come in on a queue, a Qt timer plays the animation."""
import os
import queue
import sys
import time

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QApplication, QMessageBox

from . import animation, audio, events, settings
from .kinds import FALLBACK, KINDS
from .overlay import Overlay
from .ui import SettingsWindow, make_tray
from .watcher import Watcher


class App:
    def __init__(self, inbox):
        self.inbox = inbox
        self.config = settings.load()
        self.overlay = Overlay(animation.WIDTH, animation.HEIGHT)
        self.panel = SettingsWindow(
            self.config, lambda kind: self.celebrate(force=True, kind=kind))
        self.tray = make_tray(self.panel.open,
                              lambda: self.celebrate(force=True),
                              QApplication.quit)
        self.watcher = Watcher()
        self.started = None
        self.frames = QTimer()
        self.frames.setTimerType(Qt.PreciseTimer)
        self.frames.timeout.connect(self._frame)
        self.poller = QTimer()
        self.poller.timeout.connect(self._poll)
        self.poller.start(100)

    def _poll(self):
        while not self.inbox.empty():
            event = self.inbox.get()
            if event.type == "quit":
                QApplication.quit()
                return
            if event.type == "settings":
                self.panel.open()
            else:
                self.celebrate(event.message, event.type == "test", event.kind)
        self.watcher.sync(self.config.enabled and self.config.watch_app)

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
        self._frame()
        self.overlay.appear()
        self.frames.start(1000 // animation.FPS)

    def _frame(self):
        t = time.monotonic() - self.started
        if t >= self.length:
            self.frames.stop()
            self.overlay.hide()
            self.started = None
            return
        self.overlay.draw(animation.render(t, self.length, self.text,
                                           self.kind))


def main(open_settings=False, installed=False):
    inbox = queue.Queue()
    try:
        server = events.serve(inbox.put)
    except OSError:
        # Already running (or port busy): just ask it to show the panel.
        events.send("settings")
        return
    # Wayland does not let windows place themselves; use XWayland if present.
    if (sys.platform.startswith("linux") and os.environ.get("WAYLAND_DISPLAY")
            and os.environ.get("DISPLAY")):
        os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
    try:
        qt = QApplication.instance() or QApplication(sys.argv[:1])
        qt.setQuitOnLastWindowClosed(False)
        app = App(inbox)
        if open_settings or installed:
            app.panel.open()
        if installed:
            QMessageBox.information(
                app.panel, "Claude Buddy kuruldu",
                "Masaüstüne 'Claude Buddy' kısayolu oluşturuldu!\n\n"
                "Açılan sayfada sıradaki adımlar anlatılıyor.")
        qt.exec()
        app.watcher.sync(False)
    finally:
        server.shutdown()
        server.server_close()
