
import getos
from PyQt5 import QtWidgets, QtCore, QtGui
from helpers import themes, rsc, svg

class ConfigPopup(QtWidgets.QFrame):
    action = QtCore.pyqtSignal(str, str)
    def __init__(self, font, settings, func, status, name):
        super().__init__()

        self.font = font
        self.theme = settings.get("theme")
        self.name = name

        if getos.os() == "Windows":
            self.setWindowFlags(QtCore.Qt.FramelessWindowHint | QtCore.Qt.Popup | QtCore.Qt.Tool)
        else:
            self.setWindowFlags(QtCore.Qt.FramelessWindowHint | QtCore.Qt.Popup)

        self.layout = QtWidgets.QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)

        self.container = QtWidgets.QFrame()
        self.container.setStyleSheet(f"""
        QFrame {{
            background: {themes.get_color(self.theme, "QMainWindow")};
            border-radius: 10px;
        }}

        QPushButton {{
            border: none;
            color: {themes.get_color(self.theme, "text")};
            text-align: left;
            background: transparent;
        }}

        QPushButton:hover {{
            background: {themes.get_color(self.theme, "QPushButton:hover")};
            border-radius: 5px;
        }}
        """)

        self.inner = QtWidgets.QVBoxLayout(self.container)

        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)

        if status == "Enabled":
            self.btn_disable = QtWidgets.QPushButton("Disable")
            self.btn_disable.setFixedSize(70, 30)
            self.btn_disable.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/pause.svg"), color="#ffffff"))
            self.btn_disable.setFont(self.font)
            self.btn_disable.clicked.connect(lambda: self.make_action("Disable"))
            self.btn_disable.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))

            self.inner.addWidget(self.btn_disable)

        elif status == "Disabled":
            self.btn_enable = QtWidgets.QPushButton("Enable")
            self.btn_enable.setFixedSize(70, 30)
            self.btn_enable.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/play.svg"), color="#ffffff"))
            self.btn_enable.setFont(self.font)
            self.btn_enable.clicked.connect(lambda: self.make_action("Enable"))
            self.btn_enable.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))

            self.inner.addWidget(self.btn_enable)

        self.btn_del = QtWidgets.QPushButton("Delete")
        self.btn_del.setFixedSize(70, 30)
        self.btn_del.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/trash-2.svg"), color="#ffffff"))
        self.btn_del.setFont(self.font)
        self.btn_del.clicked.connect(lambda: self.make_action("Delete"))
        self.btn_del.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        self.btn_del.show()

        self.inner.addWidget(self.btn_del)

        self.action.connect(func)

        self.layout.addWidget(self.container)
        self.show()

    def make_action(self, a):
        self.action.emit(a, self.name)
        self.destroy()

    def closeEvent(self, event):
        self.destroy()




