
# Settings window
# Set up your settings here

from PyQt5 import QtCore, QtGui, QtWidgets
from helpers import themes, rsc, svg

class SettingsWindow(QtWidgets.QDialog):
    changed_settings = QtCore.pyqtSignal(dict)

    def __init__(self, parent, font, settings, func):
        super(SettingsWindow, self).__init__(parent)

        self.setFixedSize(280, 300)
        self.setWindowTitle("Settings")
        self.setModal(True)

        self.changed_settings.connect(func)

        self.settings = settings
        self.font = font

        self.current_theme = settings.get("theme", "dark")
        self.current_font = settings.get("font", "DIN Alternate")
        self.current_size = settings.get("size", 13)

        self.theme = self.settings.get("theme", "dark")

        self.setStyleSheet(f"""
        QDialog {{
            background-color: {themes.get_color(self.theme, "QMainWindow")}
        }}
        QComboBox {{
            background-color: #1d1f28;
            color: white;
            border: 1px solid #353849;
            border-radius: 10px;
            padding: 5px;
        }}
        QComboBox QAbstractItemView {{
            background-color: #252834;
            color: white;
            selection-background-color: #353b50;
            border: 1px solid #353849;
            outline: none; 
            selection-color: white; 
        }}
        QComboBox QAbstractItemView::item {{
            height: 35px;
            padding-left: 0px;
            border: none;
        }}
        QComboBox:hover {{
            background-color: #2d303d
        }}
        QComboBox QAbstractItemView::item:selected {{
            background-color: #353b50;
            color: #ffffff;
        }}
        QComboBox QAbstractItemView::indicator {{
            width: 0px;
            height: 0px;
        }}
        """)

        self.ui()
        self.show()

    def ui(self):
        l = QtWidgets.QLabel(self)
        l.setGeometry(0, 5, 280, 30)
        l.setText("Theme:")
        l.setFont(self.font)
        l.setAlignment(QtCore.Qt.AlignCenter)

        self.theme_menu = QtWidgets.QComboBox(self)
        self.theme_menu.setGeometry(10, 40, 260, 30)
        self.theme_menu.addItems(["dark", "light"])
        self.theme_menu.setFont(self.font)
        self.theme_menu.setItemIcon(0, svg.get_svg(rsc.get_asset_file("assets/svg/moon.svg"), color="#ffffff"))
        self.theme_menu.setItemIcon(1, svg.get_svg(rsc.get_asset_file("assets/svg/sun.svg"), color="#ffffff"))
        self.theme_menu.setCurrentText(self.current_theme)
        self.theme_menu.currentIndexChanged.connect(self.change_current_theme)

        l = QtWidgets.QLabel(self)
        l.setGeometry(0, 80, 280, 30)
        l.setText("Font:")
        l.setFont(self.font)
        l.setAlignment(QtCore.Qt.AlignCenter)

        self.font_menu = QtWidgets.QComboBox(self)
        self.font_menu.setGeometry(10, 115, 260, 30)
        self.font_menu.addItems(QtGui.QFontDatabase().families())
        self.font_menu.setFont(self.font)
        self.font_menu.setCurrentText(self.current_font)
        self.font_menu.currentIndexChanged.connect(self.change_current_font)

        l = QtWidgets.QLabel(self)
        l.setGeometry(0, 150, 280, 30)
        l.setText("Font size:")
        l.setFont(self.font)
        l.setAlignment(QtCore.Qt.AlignCenter)

        self.font_size_menu = QtWidgets.QComboBox(self)
        self.font_size_menu.setGeometry(10, 185, 260, 30)
        self.font_size_menu.addItems(["5", "6","7", "8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20", "21", "22", "23", "24", "25"])
        self.font_size_menu.setFont(self.font)
        self.font_size_menu.setCurrentText(str(self.current_size))
        self.font_size_menu.currentIndexChanged.connect(self.change_current_size)

        btn = QtWidgets.QPushButton(self)
        btn.setGeometry(10, 225, 260, 30)
        btn.setFont(self.font)
        btn.setText("Save")
        btn.clicked.connect(self.save_settings)

    def change_current_theme(self):
        self.current_theme = self.theme_menu.currentText().lower()

    def change_current_font(self):
        self.current_font = self.font_menu.currentText()

    def change_current_size(self):
        self.current_size = int(self.font_size_menu.currentText())

    def save_settings(self):
        self.settings["theme"] = self.current_theme
        self.settings["font"] = self.current_font
        self.settings["size"] = self.current_size
        self.changed_settings.emit(self.settings)
        self.close()