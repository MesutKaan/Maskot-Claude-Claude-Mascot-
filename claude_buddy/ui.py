"""The pixel-themed settings panel and the tray icon (Qt)."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QImage, QPixmap
from PySide6.QtWidgets import (QCheckBox, QGridLayout, QLabel, QMenu,
                               QMessageBox, QPushButton, QSlider,
                               QSystemTrayIcon, QVBoxLayout, QWidget)

from . import autostart, hooks, settings as store
from .kinds import KINDS
from .sprites import Canvas, draw_mascot

STYLE = """
QWidget { background: #2b1b17; color: #ffe9c2; font-weight: bold; }
QLabel#title { color: #f08034; font-size: 18px; }
QPushButton { background: #f08034; color: #2b1b17; padding: 6px;
              border: 2px solid #ffd642; border-radius: 0; }
QPushButton:pressed { background: #ffd642; }
"""


def mascot_icon():
    art = Canvas(44, 44)
    draw_mascot(art, 22, 39)
    image = QImage(bytes(art.data), 44, 44, 176, QImage.Format_RGBA8888)
    return QIcon(QPixmap.fromImage(image.copy()))


class SettingsWindow(QWidget):
    def __init__(self, config, on_test):
        super().__init__()
        self.config, self.on_test = config, on_test
        self.setWindowTitle("Claude Buddy")
        self.setWindowIcon(mascot_icon())
        self.setStyleSheet(STYLE)
        layout = QVBoxLayout(self)
        title = QLabel("★ CLAUDE BUDDY ★", objectName="title")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        self.enabled = self._check(layout, "Bildirimler açık", config.enabled)
        self.sound = self._check(layout, "Ses açık", config.sound)
        self.volume = self._slider(layout, "Ses seviyesi", 0, 100,
                                   round(config.volume * 100))
        self.duration = self._slider(layout, "Animasyon süresi (yarım sn)",
                                     5, 16, round(config.duration * 2))
        self.watch = self._check(layout, "Claude uygulamasını izle (deneme)",
                                 config.watch_app)
        self.startup = QCheckBox("Bilgisayar açılınca başlat")
        self.startup.setChecked(autostart.is_enabled())
        self.startup.toggled.connect(self._startup)
        layout.addWidget(self.startup)

        layout.addWidget(QLabel("▶ TEST ET"))
        grid = QGridLayout()
        for n, (kind, (_, label)) in enumerate(KINDS.items()):
            button = QPushButton(label)
            button.clicked.connect(lambda _=False, k=kind: self._test(k))
            grid.addWidget(button, n // 2, n % 2)
        layout.addLayout(grid)
        for text, install in (("Claude Code'a bağla", True),
                              ("Bağlantıyı kaldır", False)):
            button = QPushButton(text)
            button.clicked.connect(lambda _=False, i=install: self._hook(i))
            layout.addWidget(button)

    def _check(self, layout, text, value):
        box = QCheckBox(text)
        box.setChecked(value)
        box.toggled.connect(self._apply)
        layout.addWidget(box)
        return box

    def _slider(self, layout, text, low, high, value):
        layout.addWidget(QLabel(text))
        slider = QSlider(Qt.Horizontal)
        slider.setRange(low, high)
        slider.setValue(value)
        slider.valueChanged.connect(self._apply)
        layout.addWidget(slider)
        return slider

    def open(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _apply(self, *_):
        if not hasattr(self, "watch"):
            return  # still being built
        self.config.enabled = self.enabled.isChecked()
        self.config.sound = self.sound.isChecked()
        self.config.volume = self.volume.value() / 100
        self.config.duration = self.duration.value() / 2
        self.config.watch_app = self.watch.isChecked()
        store.save(self.config)

    def _test(self, kind):
        self._apply()
        self.on_test(kind)

    def _startup(self, enabled):
        try:
            autostart.set_enabled(enabled)
        except OSError as error:
            QMessageBox.warning(self, "Claude Buddy", str(error))

    def _hook(self, install):
        try:
            path = hooks.update(install)
        except (OSError, ValueError, AttributeError) as error:
            QMessageBox.warning(self, "Claude Buddy",
                                "settings.json değiştirilemedi:\n%s" % error)
            return
        QMessageBox.information(
            self, "Claude Buddy",
            ("Bağlandı." if install else "Bağlantı kaldırıldı.")
            + "\n%s\n\nClaude Code'u yeniden başlat." % path)


def make_tray(open_settings, test, leave):
    """Return the tray icon, or None where the desktop has no tray."""
    if not QSystemTrayIcon.isSystemTrayAvailable():
        return None
    tray = QSystemTrayIcon(mascot_icon())
    menu = QMenu()
    for text, action in (("Test", test), ("Ayarlar", open_settings),
                         ("Çıkış", leave)):
        menu.addAction(text).triggered.connect(lambda _=False, a=action: a())
    tray.setContextMenu(menu)
    tray.menu = menu  # keep a reference
    tray.activated.connect(
        lambda reason: reason == QSystemTrayIcon.Trigger and open_settings())
    tray.setToolTip("Claude Buddy")
    tray.show()
    return tray
