
# Adding new bind window
# Add your bind here

import os
import subprocess

import getos
import getpass
import json
from PyQt5 import QtCore, QtWidgets, QtGui
from helpers import bindbtn, svg, rsc, themes

class NewBindWindow(QtWidgets.QDialog):
    def __init__(self, parent, font, settings):
        super(NewBindWindow, self).__init__(parent)

        self.new_bind = {}
        self.name = None

        self.font = font
        self.settings = settings

        theme = self.settings.get("theme")

        self.setFixedSize(320, 350)
        self.setWindowTitle("New Bind")
        self.setModal(True)
        self.setStyleSheet(f"""
        QDialog {{
            background-color: {themes.get_color(theme, "QMainWindow")};
        }}
        QLabel {{
            color: #5e5e5e;
        }}
        QMessageBox {{
            background-color: {themes.get_color(theme, "QMainWindow")};
            border: 1px solid #383b4a;
            border-radius: 12px;
        }}
        QMessageBox QLabel {{
            color: #e6e7ee;
            background: transparent;
            font-size: 13px;
            padding: 8px;
        }}
        QMessageBox QLabel#qt_msgbox_label {{
            color: #e6e7ee;
            font-size: 14px;
            font-weight: 500;
        }}
        QMessageBox QLabel#qt_msgboxex_icon_label {{
            padding: 10px;
        }}
        QMessageBox QPushButton {{
            background-color: {themes.get_color(theme, "QPushButton")};
            color: #e6e7ee;
            border: 1px solid {themes.get_color(theme, "QPushButton:border")};
            border-radius: 7px;
            min-width: 85px;
            min-height: 32px;
            padding: 0px 14px;
            font-size: 12px;
            font-weight: 600;
        }}
        QMessageBox QPushButton:hover {{
            background-color: {themes.get_color(theme, "QPushButton:hover")};
            border-color: {themes.get_color(theme, "QPushButton:hover")};
        }}
        QMessageBox QPushButton:pressed {{
            background-color: {themes.get_color(theme, "QPushButton:hover")};
        }}
        QMessageBox QPushButton:default {{
            background-color: {themes.get_color(theme, "QPushButton")};
            color: white;
            border: 1px solid {themes.get_color(theme, "QPushButton:border")};
        }}
        QMessageBox QPushButton:default:hover {{
            background-color: {themes.get_color(theme, "QPushButton:hover")};
            border-color: {themes.get_color(theme, "QPushButton:border")};
        }}
        QMessageBox QPushButton:focus {{
            outline: none;
            border: 1px solid {themes.get_color(theme, "QPushButton:border")};
        }}
        QMessageBox QCheckBox {{
            color: #c5c8d6;
            spacing: 8px;
        }}
        QMessageBox QCheckBox::indicator {{
            width: 15px;
            height: 15px;
        }}
        QMessageBox QCheckBox::indicator:unchecked {{
            background-color: #292c3b;
            border: 1px solid #555a70;
            border-radius: 4px;
        }}
        QMessageBox QCheckBox::indicator:checked {{
            background-color: #5268d8;
            border: 1px solid #7185ff;
            border-radius: 4px;
        }}
        QLineEdit {{
            background-color: #1e202c;
            color: white;
            border: 1px solid #7b789c;
            border-radius: 10px;
            padding: 5px 14px;
            selection-color: white;
        }}
        QLineEdit:hover {{
            background-color: #1e202c;
            border: 1px solid #7b789c;
        }}
        QLineEdit:focus {{
            background-color: #222533;
            border: 1px solid #a4a0cd;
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
        l3 = QtWidgets.QLabel(self)
        l3.setGeometry(QtCore.QRect(0, 5, 320, 20))
        l3.setText("Bind name:")
        l3.setAlignment(QtCore.Qt.AlignCenter)
        l3.setStyleSheet("color: #5e5e5e;")
        l3.setFont(self.font)

        l1 = QtWidgets.QLabel(self)
        l1.setGeometry(QtCore.QRect(0, 63, 320, 20))
        l1.setText("Hotkey:")
        l1.setAlignment(QtCore.Qt.AlignCenter)
        l1.setStyleSheet("color: #5e5e5e;")
        l1.setFont(self.font)

        l2 = QtWidgets.QLabel(self)
        l2.setGeometry(QtCore.QRect(0, 123, 320, 20))
        l2.setText("What to execute:")
        l2.setAlignment(QtCore.Qt.AlignCenter)
        l2.setStyleSheet("color: #5e5e5e;")
        l2.setFont(self.font)

        self.bind_name_entry = QtWidgets.QLineEdit(self)
        self.bind_name_entry.setGeometry(QtCore.QRect(50, 30, 230, 30))
        self.bind_name_entry.setAlignment(QtCore.Qt.AlignCenter)
        self.bind_name_entry.setPlaceholderText("e.g. Open my folder")
        self.bind_name_entry.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        self.bind_name_entry.setFont(self.font)

        self.bind_btn = bindbtn.BindButton(self)
        self.bind_btn.setText("Press to set bind")
        self.bind_btn.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/keyboard.svg"), color="#ffffff"))
        self.bind_btn.setGeometry(QtCore.QRect(50, 88, 230, 30))
        self.bind_btn.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        self.bind_btn.setFont(self.font)

        self.action_menu = QtWidgets.QComboBox(self)
        self.action_menu.setGeometry(QtCore.QRect(50, 148, 230, 30))
        self.action_menu.addItems(["Open file", "Open folder", "Write command in terminal / cmd", "Move mouse", "Shutdown device", "Reboot device", "Exit current user", "Disable / Enable Wi-Fi", "Volume up", "Volume down"])
        self.action_menu.setItemIcon(0, svg.get_svg(rsc.get_asset_file("assets/svg/file.svg"), color="#ffffff"))
        self.action_menu.setItemIcon(1, svg.get_svg(rsc.get_asset_file("assets/svg/folder-open.svg"), color="#ffffff"))
        self.action_menu.setItemIcon(2, svg.get_svg(rsc.get_asset_file("assets/svg/terminal.svg"), color="#ffffff"))
        self.action_menu.setItemIcon(3, svg.get_svg(rsc.get_asset_file("assets/svg/mouse-pointer-2.svg"), color="#ffffff"))
        self.action_menu.setItemIcon(4, svg.get_svg(rsc.get_asset_file("assets/svg/power.svg"), color="#ffffff"))
        self.action_menu.setItemIcon(5, svg.get_svg(rsc.get_asset_file("assets/svg/rotate-ccw.svg"), color="#ffffff"))
        self.action_menu.setItemIcon(6, svg.get_svg(rsc.get_asset_file("assets/svg/log-out.svg"), color="#ffffff"))
        self.action_menu.setItemIcon(7, svg.get_svg(rsc.get_asset_file("assets/svg/wifi.svg"), color="#ffffff"))
        self.action_menu.setItemIcon(8, svg.get_svg(rsc.get_asset_file("assets/svg/volume-2.svg"), color="#ffffff"))
        self.action_menu.setItemIcon(9, svg.get_svg(rsc.get_asset_file("assets/svg/volume-1.svg"), color="#ffffff"))
        self.action_menu.currentTextChanged.connect(self.update_current_selected_item)
        self.action_menu.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        self.action_menu.setFont(self.font)

        self.bind_config_box = QtWidgets.QFrame(self)
        self.bind_config_box.setGeometry(QtCore.QRect(0, 185, 320, 115))
        self.bind_config_box.setStyleSheet("background-color: transparent")

        self.create_btn = QtWidgets.QPushButton(self)
        self.create_btn.setGeometry(QtCore.QRect(50, 310, 230, 30))
        self.create_btn.setText("Save bind")
        self.create_btn.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/check.svg"), color="#ffffff"))
        self.create_btn.clicked.connect(self.create_bind)
        self.create_btn.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        self.create_btn.setFont(self.font)

        self.update_current_selected_item()

    def update_current_selected_item(self):
        for widget in self.bind_config_box.findChildren(QtWidgets.QWidget):
            widget.deleteLater()

        self.bind_config_box.show()

        action = self.action_menu.currentText()

        if action == "Open file":
            l = QtWidgets.QLabel(self.bind_config_box)
            l.setGeometry(QtCore.QRect(0, 0, 320, 30))
            l.setText("File path:")
            l.setAlignment(QtCore.Qt.AlignCenter)
            l.setStyleSheet("color: #5e5e5e;")
            l.setFont(self.font)
            l.show()

            self.path_entry = QtWidgets.QLineEdit(self.bind_config_box)
            self.path_entry.setGeometry(QtCore.QRect(10, 40, 210, 30))
            self.path_entry.setFont(self.font)
            self.path_entry.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
            self.path_entry.setStyleSheet("""
            QLineEdit {
                background-color: #1e202c;
                color: white;
                border: 1px solid #7b789c;
                border-radius: 10px;
                padding: 5px 14px;
                selection-color: white;
            }
            QLineEdit:hover {
                background-color: #1e202c;
                border: 1px solid #7b789c;
            }
            QLineEdit:focus {
                background-color: #222533;
                border: 1px solid #a4a0cd;
            }
            """)
            if getos.os() == "Darwin":
                self.path_entry.setPlaceholderText(f"/Users/{getpass.getuser()}")
            else:
                self.path_entry.setPlaceholderText(f"C:/Users/{getpass.getuser()}")
            self.path_entry.show()

            self.btn_browse = QtWidgets.QPushButton(self.bind_config_box)
            self.btn_browse.setGeometry(QtCore.QRect(225, 40, 85, 30))
            self.btn_browse.setText("Browse...")
            self.btn_browse.setFont(self.font)
            self.btn_browse.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
            self.btn_browse.setStyleSheet("""        
            QPushButton {
                background-color: #282836;
                color: white;
                border-radius: 10px;
                border: 1px solid #353746;
            }
            QPushButton:hover {
                background-color: #3e3e4f
            }""")
            self.btn_browse.clicked.connect(self.browse_file)
            self.btn_browse.show()

        elif action == "Open folder":
            l = QtWidgets.QLabel(self.bind_config_box)
            l.setGeometry(QtCore.QRect(0, 0, 320, 30))
            l.setText("Folder path:")
            l.setAlignment(QtCore.Qt.AlignCenter)
            l.setStyleSheet("color: #5e5e5e;")
            l.setFont(self.font)
            l.show()

            self.dir_path_entry = QtWidgets.QLineEdit(self.bind_config_box)
            self.dir_path_entry.setGeometry(QtCore.QRect(10, 40, 210, 30))
            self.dir_path_entry.setFont(self.font)
            self.dir_path_entry.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
            self.dir_path_entry.setStyleSheet("""
            QLineEdit {
                background-color: #1e202c;
                color: white;
                border: 1px solid #7b789c;
                border-radius: 10px;
                padding: 5px 14px;
                selection-color: white;
            }
            QLineEdit:hover {
                background-color: #1e202c;
                border: 1px solid #7b789c;
            }
            QLineEdit:focus {
                background-color: #222533;
                border: 1px solid #a4a0cd;
            }
            """)
            if getos.os() == "Darwin":
                self.dir_path_entry.setPlaceholderText(f"/Users/{getpass.getuser()}")
            else:
                self.dir_path_entry.setPlaceholderText(f"C:/Users/{getpass.getuser()}")
            self.dir_path_entry.show()

            self.dir_btn_browse = QtWidgets.QPushButton(self.bind_config_box)
            self.dir_btn_browse.setGeometry(QtCore.QRect(225, 40, 85, 30))
            self.dir_btn_browse.setText("Browse...")
            self.dir_btn_browse.setFont(self.font)
            self.dir_btn_browse.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
            self.dir_btn_browse.setStyleSheet("""        
            QPushButton {
                background-color: #282836;
                color: white;
                border-radius: 10px;
                border: 1px solid #353746;
            }
            QPushButton:hover {
                background-color: #3e3e4f
            }""")
            self.dir_btn_browse.clicked.connect(self.browse_dir)
            self.dir_btn_browse.show()

        elif action == "Write command in terminal / cmd":
            l = QtWidgets.QLabel(self.bind_config_box)
            l.setGeometry(QtCore.QRect(0, 0, 320, 30))
            l.setText("Terminal command:")
            l.setAlignment(QtCore.Qt.AlignCenter)
            l.setStyleSheet("color: #5e5e5e;")
            l.setFont(self.font)
            l.show()

            self.cmd_line_entry = QtWidgets.QLineEdit(self.bind_config_box)
            self.cmd_line_entry.setGeometry(QtCore.QRect(10, 35, 300, 30))
            self.cmd_line_entry.setFont(self.font)
            self.cmd_line_entry.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
            self.cmd_line_entry.setStyleSheet("""
            QLineEdit {
                background-color: #1e202c;
                color: white;
                border: 1px solid #7b789c;
                border-radius: 10px;
                padding: 5px 14px;
                selection-color: white;
            }
            QLineEdit:hover {
                background-color: #1e202c;
                border: 1px solid #7b789c;
            }
            QLineEdit:focus {
                background-color: #222533;
                border: 1px solid #a4a0cd;
            }
            """)
            self.cmd_line_entry.setPlaceholderText(f"echo Hello, World")
            self.cmd_line_entry.show()

            l2 = QtWidgets.QLabel(self.bind_config_box)
            l2.setGeometry(QtCore.QRect(0, 63, 320, 30))
            l2.setText("Safety Warning:")
            l2.setStyleSheet("color: yellow")
            l2.setAlignment(QtCore.Qt.AlignCenter)
            l2.setFont(self.font)
            l2.show()

            l3 = QtWidgets.QLabel(self.bind_config_box)
            l3.setGeometry(QtCore.QRect(0, 78, 320, 30))
            l3.setText("If you dont know how to use cmd,")
            l3.setStyleSheet("color: yellow")
            l3.setAlignment(QtCore.Qt.AlignCenter)
            l3.setFont(self.font)
            l3.show()

            l4 = QtWidgets.QLabel(self.bind_config_box)
            l4.setGeometry(QtCore.QRect(0, 93, 320, 30))
            l4.setText("dont try to run any commands here")
            l4.setStyleSheet("color: yellow")
            l4.setAlignment(QtCore.Qt.AlignCenter)
            l4.setFont(self.font)
            l4.show()

        elif action == "Move mouse":
            l = QtWidgets.QLabel(self.bind_config_box)
            l.setGeometry(QtCore.QRect(0, 0, 320, 30))
            l.setText("Coordinates:")
            l.setAlignment(QtCore.Qt.AlignCenter)
            l.setFont(self.font)
            l.show()

            self.path_x_entry = QtWidgets.QLineEdit(self.bind_config_box)
            self.path_x_entry.setGeometry(QtCore.QRect(7, 35, 150, 30))
            self.path_x_entry.setFont(self.font)
            self.path_x_entry.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
            self.path_x_entry.setStyleSheet("""
            QLineEdit {
                background-color: #1e202c;
                color: white;
                border: 1px solid #7b789c;
                border-radius: 10px;
                padding: 5px 14px;
                selection-color: white;
            }
            QLineEdit:hover {
                background-color: #1e202c;
                border: 1px solid #7b789c;
            }
            QLineEdit:focus {
                background-color: #222533;
                border: 1px solid #a4a0cd;
            }
            """)
            self.path_x_entry.setPlaceholderText("X")
            self.path_x_entry.show()

            self.path_y_entry = QtWidgets.QLineEdit(self.bind_config_box)
            self.path_y_entry.setGeometry(QtCore.QRect(163, 35, 150, 30))
            self.path_y_entry.setFont(self.font)
            self.path_y_entry.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
            self.path_y_entry.setStyleSheet("""
            QLineEdit {
                background-color: #1e202c;
                color: white;
                border: 1px solid #7b789c;
                border-radius: 10px;
                padding: 5px 14px;
                selection-color: white;
            }
            QLineEdit:hover {
                background-color: #1e202c;
                border: 1px solid #7b789c;
            }
            QLineEdit:focus {
                background-color: #222533;
                border: 1px solid #a4a0cd;
            }
            """)
            self.path_y_entry.setPlaceholderText("Y")
            self.path_y_entry.show()

        elif action == "Shutdown device":
            l = QtWidgets.QLabel(self.bind_config_box)
            l.setGeometry(QtCore.QRect(0, 0, 320, 30))
            l.setText("Device will shutdown when bind will be pressed.")
            l.setAlignment(QtCore.Qt.AlignCenter)
            l.setFont(self.font)
            l.show()

            if getos.os() == "Darwin":
                l2 = QtWidgets.QLabel(self.bind_config_box)
                l2.setGeometry(QtCore.QRect(0, 20, 320, 30))
                l2.setText("On macOS devices app cant shutdown")
                l2.setAlignment(QtCore.Qt.AlignCenter)
                l2.setFont(self.font)
                l2.setStyleSheet("color: yellow")
                l2.show()

                l3 = QtWidgets.QLabel(self.bind_config_box)
                l3.setGeometry(QtCore.QRect(0, 40, 320, 30))
                l3.setText("without sudo access. Enter password of current")
                l3.setAlignment(QtCore.Qt.AlignCenter)
                l3.setFont(self.font)
                l3.setStyleSheet("color: yellow")
                l3.show()

                l4 = QtWidgets.QLabel(self.bind_config_box)
                l4.setGeometry(QtCore.QRect(0, 60, 320, 30))
                l4.setText("user below.")
                l4.setAlignment(QtCore.Qt.AlignCenter)
                l4.setFont(self.font)
                l4.setStyleSheet("color: yellow")
                l4.show()

                self.password_entry = QtWidgets.QLineEdit(self.bind_config_box)
                self.password_entry.setGeometry(QtCore.QRect(10, 85, 300, 30))
                self.password_entry.setFont(self.font)
                self.password_entry.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
                self.password_entry.setStyleSheet("""
                QLineEdit {
                    background-color: #1e202c;
                    color: white;
                    border: 1px solid #7b789c;
                    border-radius: 10px;
                    padding: 5px 14px;
                    selection-color: white;
                }
                QLineEdit:hover {
                    background-color: #1e202c;
                    border: 1px solid #7b789c;
                }
                QLineEdit:focus {
                    background-color: #222533;
                    border: 1px solid #a4a0cd;
                }
                """)
                self.password_entry.setPlaceholderText("Password...")
                self.password_entry.show()

        elif action == "Reboot device":
            l = QtWidgets.QLabel(self.bind_config_box)
            l.setGeometry(QtCore.QRect(0, 0, 320, 30))
            l.setText("Device will reboot when bind will be pressed.")
            l.setAlignment(QtCore.Qt.AlignCenter)
            l.setFont(self.font)
            l.show()

            if getos.os() == "Darwin":
                l2 = QtWidgets.QLabel(self.bind_config_box)
                l2.setGeometry(QtCore.QRect(0, 20, 320, 30))
                l2.setText("On macOS devices app cant reboot")
                l2.setAlignment(QtCore.Qt.AlignCenter)
                l2.setFont(self.font)
                l2.setStyleSheet("color: yellow")
                l2.show()

                l3 = QtWidgets.QLabel(self.bind_config_box)
                l3.setGeometry(QtCore.QRect(0, 40, 320, 30))
                l3.setText("without sudo access. Enter password of current")
                l3.setAlignment(QtCore.Qt.AlignCenter)
                l3.setFont(self.font)
                l3.setStyleSheet("color: yellow")
                l3.show()

                l4 = QtWidgets.QLabel(self.bind_config_box)
                l4.setGeometry(QtCore.QRect(0, 60, 320, 30))
                l4.setText("user below.")
                l4.setAlignment(QtCore.Qt.AlignCenter)
                l4.setFont(self.font)
                l4.setStyleSheet("color: yellow")
                l4.show()

                self.password_entry = QtWidgets.QLineEdit(self.bind_config_box)
                self.password_entry.setGeometry(QtCore.QRect(10, 85, 300, 30))
                self.password_entry.setFont(self.font)
                self.password_entry.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
                self.password_entry.setStyleSheet("""
                QLineEdit {
                    background-color: #1e202c;
                    color: white;
                    border: 1px solid #7b789c;
                    border-radius: 10px;
                    padding: 5px 14px;
                    selection-color: white;
                }
                QLineEdit:hover {
                    background-color: #1e202c;
                    border: 1px solid #7b789c;
                }
                QLineEdit:focus {
                    background-color: #222533;
                    border: 1px solid #a4a0cd;
                }
                """)
                self.password_entry.setPlaceholderText("Password...")
                self.password_entry.show()

        elif action == "Exit current user":
            l = QtWidgets.QLabel(self.bind_config_box)
            l.setGeometry(QtCore.QRect(0, 0, 320, 30))
            l.setText("Device screen will be blocked\nwhen bind will be pressed.")
            l.setAlignment(QtCore.Qt.AlignCenter)
            l.setFont(self.font)
            l.show()

        elif action == "Disable / Enable Wi-Fi":
            l = QtWidgets.QLabel(self.bind_config_box)
            l.setGeometry(QtCore.QRect(0, 0, 320, 30))
            l.setText("Wi-Fi be enabled or disabled\nwhen bind will be pressed.")
            l.setAlignment(QtCore.Qt.AlignCenter)
            l.setFont(self.font)
            l.show()

        elif action == "Volume up":
            l = QtWidgets.QLabel(self.bind_config_box)
            l.setGeometry(QtCore.QRect(0, 0, 320, 30))
            l.setText("By how many percents:")
            l.setAlignment(QtCore.Qt.AlignCenter)
            l.setStyleSheet("color: #5e5e5e;")
            l.setFont(self.font)
            l.show()

            self.vol_up_per_entry = QtWidgets.QLineEdit(self.bind_config_box)
            self.vol_up_per_entry.setGeometry(QtCore.QRect(10, 35, 300, 30))
            self.vol_up_per_entry.setFont(self.font)
            self.vol_up_per_entry.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
            self.vol_up_per_entry.setStyleSheet("""
            QLineEdit {
                background-color: #1e202c;
                color: white;
                border: 1px solid #7b789c;
                border-radius: 10px;
                padding: 5px 14px;
                selection-color: white;
            }
            QLineEdit:hover {
                background-color: #1e202c;
                border: 1px solid #7b789c;
            }
            QLineEdit:focus {
                background-color: #222533;
                border: 1px solid #a4a0cd;
            }
            """)
            self.vol_up_per_entry.show()

        elif action == "Volume down":
            l = QtWidgets.QLabel(self.bind_config_box)
            l.setGeometry(QtCore.QRect(0, 0, 320, 30))
            l.setText("By how many percents:")
            l.setAlignment(QtCore.Qt.AlignCenter)
            l.setFont(self.font)
            l.show()

            self.vol_down_per_entry = QtWidgets.QLineEdit(self.bind_config_box)
            self.vol_down_per_entry.setGeometry(QtCore.QRect(10, 35, 300, 30))
            self.vol_down_per_entry.setFont(self.font)
            self.vol_down_per_entry.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
            self.vol_down_per_entry.setStyleSheet("""
            QLineEdit {
                background-color: #1e202c;
                color: white;
                border: 1px solid #7b789c;
                border-radius: 10px;
                padding: 5px 14px;
                selection-color: white;
            }
            QLineEdit:hover {
                background-color: #1e202c;
                border: 1px solid #7b789c;
            }
            QLineEdit:focus {
                background-color: #222533;
                border: 1px solid #a4a0cd;
            }
            """)
            self.vol_down_per_entry.show()

    def browse_file(self):
        p, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Open file", "", "All Files (*);;")
        if p and os.path.exists(p):
            self.path_entry.setText(p)

    def browse_dir(self):
        p = QtWidgets.QFileDialog.getExistingDirectory(self, "Open directory", "")
        if p and os.path.exists(p):
            self.dir_path_entry.setText(p)

    def create_bind(self):
        action = self.action_menu.currentText()

        name = self.bind_name_entry.text()
        bind = self.bind_btn.saved_combination

        if name == "":
            QtWidgets.QMessageBox.information(self, "", "Name cant be empty.")
            return
        if bind == []:
            QtWidgets.QMessageBox.information(self, "", "Bind is not set.")
            return
        if action == "Open file":
            path = self.path_entry.text()
            if not os.path.exists(path):
                QtWidgets.QMessageBox.information(self, "", f"File:\n{path}\n does not exist.")
                return
            if os.path.isdir(path):
                QtWidgets.QMessageBox.information(self, "", f"{path}\nis not a valid file.")
                return
            self.new_bind = {"bind": bind, "command": action, "path": path, "used": 0, "status": "Enabled"}
            self.name = name
        elif action == "Open folder":
            path = self.dir_path_entry.text()
            if not os.path.exists(path):
                QtWidgets.QMessageBox.information(self, "", f"Folder:\n{path}\n does not exist.")
                return
            if not os.path.isdir(path):
                QtWidgets.QMessageBox.information(self, "", f"{path}\nis not a valid folder.")
                return
            self.new_bind = {"bind": bind, "command": action, "path": path, "used": 0, "status": "Enabled"}
            self.name = name
        elif action == "Write command in terminal / cmd":
            line = self.cmd_line_entry.text()
            if line == "":
                QtWidgets.QMessageBox.information(self, "", "Command cant be empty")
                return
            self.new_bind = {"bind": bind, "command": action, "cmd": line, "used": 0, "status": "Enabled"}
            self.name = name
        elif action == "Move mouse":
            x = self.path_x_entry.text()
            y = self.path_y_entry.text()
            try:
                x = int(x)
                y = int(y)
            except:
                QtWidgets.QMessageBox.information(self, "", "Coordinate must be an integer")
                return
            if x >= 3841:
                QtWidgets.QMessageBox.information(self, "", "X coordinate cant be more than 3840")
                return
            if y >= 2161:
                QtWidgets.QMessageBox.information(self, "", "Y coordinate cant be more than 2160")
                return
            self.new_bind = {"bind": bind, "command": action, "x": x, "y": y, "used": 0, "status": "Enabled"}
            self.name = name
        elif action == "Exit current user" or action == "Disable / Enable Wi-Fi":
            self.new_bind = {"bind": bind, "command": action, "used": 0, "status": "Enabled"}
            self.name = name
        elif action == "Shutdown device" or action == "Reboot device":
            password = self.password_entry.text()
            if password == "":
                QtWidgets.QMessageBox.information(self, "", "Password cant be empty")
                return
            passcheck = subprocess.run(["sudo", "-S", "-k", "file", "/"], capture_output=True, text=True, input=password+"\n")
            if passcheck.stdout.strip() == "/: directory":
                self.new_bind = {"bind": bind, "command": action, "password": password, "used": 0, "status": "Enabled"}
                self.name = name
            else:
                QtWidgets.QMessageBox.information(self, "", "Incorrect password")
                return
        elif action == "Volume up":
            try:
                p = int(self.vol_up_per_entry.text())
                if p >= 101 or p <= 0:
                    QtWidgets.QMessageBox.information(self, "", "Percent must be between 1 and 100")
                    return
            except:
                QtWidgets.QMessageBox.information(self, "", "Percent must be an integer")
                return
            self.new_bind = {"bind": bind, "command": action, "percent": p, "used": 0, "status": "Enabled"}
            self.name = name
        elif action == "Volume down":
            try:
                p = int(self.vol_down_per_entry.text())
                if p >= 101 or p <= 0:
                    QtWidgets.QMessageBox.information(self, "", "Percent must be between 1 and 100")
                    return
            except:
                QtWidgets.QMessageBox.information(self, "", "Percent must be an integer")
                return
            self.new_bind = {"bind": bind, "command": action, "percent": p, "used": 0, "status": "Enabled"}
            self.name = name
        if os.path.exists(os.path.expanduser("~/ScreenBinder/data/binds.json")):
            with open(os.path.expanduser("~/ScreenBinder/data/binds.json"), "r") as f:
                binds = json.load(f)
            if self.name in binds:
                QtWidgets.QMessageBox.information(self, "", "This bind already exists")
                return
        self.hide()
