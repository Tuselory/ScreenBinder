
# Settings window
# Set up your settings here

import version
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

        self.do_check = True

        self.current_theme = settings.get("theme", "dark")
        self.current_font = settings.get("font", "DIN Alternate")
        self.current_size = settings.get("size", 13)

        self.current_theme_ = self.current_theme
        self.current_font_ = self.current_font
        self.current_size_ = self.current_size

        self.theme = self.settings.get("theme", "dark")

        self.setStyleSheet(f"""
        QDialog {{
            background-color: {themes.get_color(self.theme, "QMainWindow")}
        }}
        QComboBox {{
            background-color: {themes.get_color(self.theme, "QPushButton")};
            color: {themes.get_color(self.theme, "text")};
            border: 1px solid {themes.get_color(self.theme, "QPushButton:border")};
            border-radius: 10px;
            padding: 5px;
        }}
        QComboBox QAbstractItemView {{
            background-color: {themes.get_color(self.theme, "QComboBox:item:view")};
            color: {themes.get_color(self.theme, "text")};
            selection-background-color: {themes.get_color(self.theme, "QComboBox:item:selection")};
            border: 1px solid {themes.get_color(self.theme, "QComboBox:item:border")};
            outline: none; 
            selection-color: {themes.get_color(self.theme, "text")}; 
        }}
        QComboBox QAbstractItemView::item {{
            height: 35px;
            padding-left: 0px;
            border: none;
        }}
        QComboBox:hover {{
            background-color: {themes.get_color(self.theme, "QPushButton:hover")};
        }}
        QComboBox QAbstractItemView::item:selected {{
            background-color: {themes.get_color(self.theme, "QComboBox:item:selected")};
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
        btn.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/check.svg"), color="#ffffff"))
        btn.setText("Save settings")
        btn.clicked.connect(self.save_settings)

        version_label = QtWidgets.QLabel(self)
        version_label.setGeometry(0, 260, 280, 30)
        version_label.setText(f"App version: {version.version()}")
        version_label.setFont(self.font)
        version_label.setAlignment(QtCore.Qt.AlignCenter)

    def change_current_theme(self):
        self.current_theme = self.theme_menu.currentText().lower()

    def change_current_font(self):
        self.current_font = self.font_menu.currentText()

    def change_current_size(self):
        self.current_size = int(self.font_size_menu.currentText())

    def save_settings(self):
        if self.current_theme_ != self.current_theme or self.current_font_ != self.current_font or self.current_size_ != self.current_size:
            self.settings["theme"] = self.current_theme
            self.settings["font"] = self.current_font
            self.settings["size"] = self.current_size
            self.changed_settings.emit(self.settings)
            self.do_check = False
            self.close()
        else:
            QtWidgets.QMessageBox.information(self, "Warning", "You dont have changed settings.")

    def closeEvent(self, event):
        if self.current_theme_ != self.current_theme or self.current_font_ != self.current_font or self.current_size_ != self.current_size:
            if self.do_check:
                if QtWidgets.QMessageBox.question(self, "Warning", "You have unsaved settings.\nAre you sure want to quit settings?") == QtWidgets.QMessageBox.Yes:
                    self.do_check = False
                    self.close()
                else:
                    event.ignore()
