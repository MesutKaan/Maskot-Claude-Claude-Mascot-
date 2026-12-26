"""Transparent, click-through, never-focused window in the screen centre."""
from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from PySide6.QtWidgets import QWidget

SIZE = 0.7  # share of the screen the buddy fills; try 0.5 or 0.9


class Overlay(QWidget):
    def __init__(self, width, height):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
                         | Qt.Tool | Qt.WindowTransparentForInput
                         | Qt.WindowDoesNotAcceptFocus)
        for attribute in (Qt.WA_TranslucentBackground,
                          Qt.WA_ShowWithoutActivating,
                          Qt.WA_MacAlwaysShowToolWindow):
            self.setAttribute(attribute)
        self.canvas_size = (width, height)
        self.image = None

    def appear(self):
        area = QGuiApplication.primaryScreen().availableGeometry()
        width, height = self.canvas_size
        # Whole-number zoom keeps the pixels crisp.
        zoom = max(2, int(min(area.width() * SIZE / width,
                              area.height() * SIZE / height)))
        box = QRect(0, 0, width * zoom, height * zoom)
        box.moveCenter(area.center())
        self.setGeometry(box)
        self.show()
        self.raise_()

    def draw(self, canvas):
        self.image = QImage(bytes(canvas.data), canvas.width, canvas.height,
                            canvas.width * 4, QImage.Format_RGBA8888).copy()
        self.update()

    def paintEvent(self, _event):
        if self.image is not None:
            painter = QPainter(self)
            painter.drawImage(self.rect(), self.image)  # nearest neighbour
