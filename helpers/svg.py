
from PyQt5 import QtCore, QtGui, QtSvg
import json
import os

def get_svg(path: str, color: str, size: int = 256) -> QtGui.QIcon:
    if os.path.exists(os.path.expanduser("~/ScreenBinder/data/settings.json")):
        with open(os.path.expanduser("~/ScreenBinder/data/settings.json")) as f:
            s = json.load(f)
    else:
        s = {"theme": "dark"}

    if s.get("theme") == "light":
        color = "#000000"

    renderer = QtSvg.QSvgRenderer(path)
    pixmap = QtGui.QPixmap(size, size)
    pixmap.fill(QtCore.Qt.transparent)

    painter = QtGui.QPainter(pixmap)
    renderer.render(painter)
    painter.setCompositionMode(QtGui.QPainter.CompositionMode_SourceIn)
    painter.fillRect(pixmap.rect(), QtGui.QColor(color))
    painter.end()

    return QtGui.QIcon(pixmap)