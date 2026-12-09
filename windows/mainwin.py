
# Main window
# All your binds are showing here

import os
import sys
import subprocess
import ctypes
import json
import getos
import version
import pynput
import pyautogui
import asyncio
from PyQt5 import QtCore, QtGui, QtWidgets
from helpers import rsc, svg, themes, tooltiplabel, popup
from pynput import keyboard
from windows.settings import SettingsWindow
from windows.newbind import NewBindWindow
from windows.lastcrashed import LastCrashedWindow

if getos.os() == "Windows":
    from winrt.windows.devices.radios import Radio, RadioKind, RadioState, RadioAccessStatus
    from helpers import wifi

if getos.os() == "Darwin":
    # This is required to stop SIGILL when clicking on dock on macOS

    import Quartz
    keyboard.Listener._EVENTS = (
        Quartz.CGEventMaskBit(Quartz.kCGEventKeyDown)
        | Quartz.CGEventMaskBit(Quartz.kCGEventKeyUp)
        | Quartz.CGEventMaskBit(Quartz.kCGEventFlagsChanged))

if getos.os() == "Windows":
    async def get_wifi_radio():
        access = await Radio.request_access_async()
        if access != RadioAccessStatus.ALLOWED:
            raise RuntimeError(f"Cant access to radio: {access}")

        radios = await Radio.get_radios_async()
        for radio in radios:
            if radio.kind == RadioKind.WI_FI:
                return radio
        raise RuntimeError("Wi-Fi not found")

    async def set_wifi(enable: bool):
        radio = await get_wifi_radio()
        state = RadioState.ON if enable else RadioState.OFF
        result = await radio.set_state_async(state)
        if result != RadioAccessStatus.ALLOWED:
            raise RuntimeError(f"Cant change state: {result}")
        print(f"Wi-Fi: {radio.state.name}")

    async def toggle_wifi():
        radio = await get_wifi_radio()
        await set_wifi(radio.state != RadioState.ON)

class MainWindow(QtWidgets.QMainWindow):
    refresh_signal = QtCore.pyqtSignal()
    tray_signal = QtCore.pyqtSignal()
    style_signal = QtCore.pyqtSignal()

    def __init__(self):
        super().__init__()

        self.setWindowTitle(f"ScreenBinder {version.version()}")
        self.setFixedSize(923, 525)

        self.binds = self.load_binds()
        self.settings = self.load_settings()

        self.refresh_signal.connect(self.refresh_binds_display)
        self.tray_signal.connect(self.create_tray)
        self.style_signal.connect(self.refresh_style)

        self.btn_icon = None
        self.l = None
        self.hotkeys = None

        if getos.os() == "Windows":
            self.setWindowIcon(rsc.get_asset_file("assets/icons/icon.ico"))
            self.wifi = wifi.WiFiController()

        self.main_font = QtGui.QFont()
        self.main_font.setFamily(str(self.settings.get("font", "DIN Alternate")))
        self.main_font.setPointSize(int(self.settings.get("size", 13)))

        self.theme = self.settings.get("theme", "dark")

        self.style_signal.emit()
        self.check_before_start()
        self.tray_signal.emit()
        self.app_ui()
        self.start_listener()
        self.refresh_signal.emit()
        self.show()

    def check_before_start(self):
        if getos.os() == "Darwin":
            import permissions as perm
            blocking = []
            if perm.input_monitoring_status() != "granted":
                blocking.append(("input", "Input Monitoring (hotkeys)"))
            if not perm.accessibility_granted():
                blocking.append(("accessibility", "Accessibility (move mouse)"))
            if blocking:
                self.show_perm_errors("\n".join("• " + t for _, t in blocking), blocking)

            QtCore.QTimer.singleShot(800, self.check_automation)

        if self.get_is_crashed().get("last_time_crashed"):
            with open(os.path.expanduser("~/ScreenBinder/data/is_crashed.json"), "w") as f:
                json.dump({"last_time_crashed": False}, f, ensure_ascii=False, indent=4)
            LastCrashedWindow(self, self.settings)

    def check_automation(self):
        if getos.os() == "Darwin":
            import permissions as perm
            subprocess.run(["open", "-g", "-a", "System Events"])
            st = perm.automation_status(ask=False)
            if st == "not_asked":
                st = perm.automation_status(ask=True)
            if st == "denied":
                QtWidgets.QMessageBox.information(
                    self, "", "Automation is denied. Volume, shutdown and lock binds won't work.\n"
                              "Enable it in System Settings → Privacy & Security → Automation.")
                perm.open_settings("automation")

    def show_perm_errors(self, n: str, p: list):
        import permissions as perm
        d = QtWidgets.QMessageBox(self)
        d.setText(f"App doesnt have these permissions:\n\n{n}\n\nGrant them in the settings,\nthen restart the app.\nClick any button to open settings.")
        close_app = d.addButton("Close app", QtWidgets.QMessageBox.ActionRole)
        open_app = d.addButton("Open app anyway", QtWidgets.QMessageBox.ActionRole)
        d.exec_()

        if d.clickedButton() == close_app:
            perm.open_settings(p[0][0])
            sys.exit(0)
        elif d.clickedButton() == open_app:
            perm.open_settings(p[0][0])
            print("app")
        else:
            perm.open_settings(p[0][0])
            sys.exit(0)
    
    def app_ui(self):
        f = QtGui.QFont(self.main_font)
        f.setPointSize(20)

        self.label_current_binds = QtWidgets.QLabel(self)
        self.label_current_binds.setGeometry(QtCore.QRect(30, 7, 200, 30))
        self.label_current_binds.setText("Current Binds")
        self.label_current_binds.setFont(f)

        self.binds_menu = QtWidgets.QScrollArea(self)
        self.binds_menu.setGeometry(QtCore.QRect(30, 45, 865, 450))
        self.binds_menu.setWidgetResizable(True)

        self.binds_container = QtWidgets.QWidget()

        self.binds_layout = QtWidgets.QVBoxLayout(self.binds_container)
        self.binds_layout.setContentsMargins(0, 0, 0, 0)
        self.binds_layout.setSpacing(2)

        self.binds_menu.setWidget(self.binds_container)

        self.new_bind_button = QtWidgets.QPushButton(self)
        self.new_bind_button.setGeometry(QtCore.QRect(703, 5, 150, 35))
        self.new_bind_button.setText(" New bind")
        self.new_bind_button.setFont(self.main_font)
        self.new_bind_button.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/plus.svg"), color="#ffffff"))
        self.new_bind_button.setIconSize(QtCore.QSize(25, 25))
        self.new_bind_button.clicked.connect(self.open_new_bind_window)
        self.new_bind_button.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))

        self.settings_btn = QtWidgets.QPushButton(self)
        self.settings_btn.setGeometry(QtCore.QRect(858, 5, 37, 35))
        self.settings_btn.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/settings.svg"), color="#d6d6d6"))
        self.settings_btn.setIconSize(QtCore.QSize(22, 22))
        self.settings_btn.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        self.settings_btn.clicked.connect(lambda: SettingsWindow(self, self.main_font, self.settings, self.change_settings))

    def change_settings(self, new):
        self.settings = new

        self.theme = self.settings.get("theme", "dark")
        self.main_font.setFamily(str(self.settings.get("font", "DIN Alternate")))
        self.main_font.setPointSize(int(self.settings.get("size", 13)))

        self.save_settings()

        f = QtGui.QFont(self.main_font)
        f.setPointSize(20)

        self.new_bind_button.setFont(self.main_font)
        self.label_current_binds.setFont(f)

        self.style_signal.emit()
        self.refresh_icons()
        self.refresh_signal.emit()

    def refresh_style(self):
        self.setStyleSheet(f"""
                QMainWindow{{
                    background-color: {themes.get_color(self.theme, "QMainWindow")};
                }}
                QLabel{{
                    background-color: transparent;
                    color: {themes.get_color(self.theme, "text")};
                }}
                QScrollArea {{
                    background: {themes.get_color(self.theme, "QScrollArea")};
                    border-radius: 10px;
                    border: 1px solid {themes.get_color(self.theme, "QScrollArea:border")};
                }}
                QScrollArea > QWidget > QWidget {{
                    background: transparent;
                }}
                QScrollBar:vertical {{
                    background: transparent;
                    width: 8px;
                }}
                QScrollBar::handle:vertical {{
                    background: {themes.get_color(self.theme, "QScrollArea:handle")};
                    border-radius: 4px;
                    min-height: 30px;
                }}
                QScrollBar::handle:vertical:hover {{
                    background: {themes.get_color(self.theme, "QScrollArea:handle:hover")};
                }}
                QScrollBar::add-line:vertical,
                QScrollBar::sub-line:vertical {{
                    height: 0px;
                    background: transparent;
                    border: none;
                }}
                QScrollBar::add-page:vertical,
                QScrollBar::sub-page:vertical {{
                    background: transparent;
                }}
                QMessageBox {{
                    background-color: {themes.get_color(self.theme, "QMainWindow")};
                    border: 1px solid #383b4a;
                    border-radius: 12px;
                }}
                QMessageBox QLabel {{
                    color: {themes.get_color(self.theme, "text")};
                    background: transparent;
                    font-size: 13px;
                    padding: 8px;
                }}
                QMessageBox QLabel#qt_msgbox_label {{
                    color: {themes.get_color(self.theme, "text")};
                    font-size: 14px;
                    font-weight: 500;
                }}
                QMessageBox QLabel#qt_msgboxex_icon_label {{
                    padding: 10px;
                }}
                QMessageBox QPushButton {{
                    background-color: {themes.get_color(self.theme, "QPushButton")};
                    color: {themes.get_color(self.theme, "text")};
                    border: 1px solid {themes.get_color(self.theme, "QPushButton:border")};
                    border-radius: 7px;
                    min-width: 85px;
                    min-height: 32px;
                    padding: 0px 14px;
                    font-size: 12px;
                    font-weight: 600;
                }}
                QMessageBox QPushButton:hover {{
                    background-color: {themes.get_color(self.theme, "QPushButton:hover")};
                    border-color: {themes.get_color(self.theme, "QPushButton:hover")};
                }}
                QMessageBox QPushButton:pressed {{
                    background-color: {themes.get_color(self.theme, "QPushButton:hover")};
                }}
                QMessageBox QPushButton:default {{
                    background-color: {themes.get_color(self.theme, "QPushButton")};
                    color: white;
                    border: 1px solid {themes.get_color(self.theme, "QPushButton:border")};
                }}
                QMessageBox QPushButton:default:hover {{
                    background-color: {themes.get_color(self.theme, "QPushButton:hover")};
                    border-color: {themes.get_color(self.theme, "QPushButton:border")};
                }}
                QMessageBox QPushButton:focus {{
                    outline: none;
                    border: 1px solid {themes.get_color(self.theme, "QPushButton:border")};
                }}
                QMessageBox QCheckBox {{
                    color: {themes.get_color(self.theme, "text")};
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
                QPushButton {{
                    background-color: {themes.get_color(self.theme, "QPushButton")};
                    color: {themes.get_color(self.theme, "text")};
                    border-radius: 10px;
                    border: 1px solid {themes.get_color(self.theme, "QPushButton:border")};;
                }}
                QPushButton:hover {{
                    background-color: {themes.get_color(self.theme, "QPushButton:hover")};
                }}
                """)

    def refresh_icons(self):
        self.new_bind_button.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/plus.svg"), color="#ffffff"))
        self.settings_btn.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/settings.svg"), color="#d6d6d6"))

    def get_is_crashed(self):
        if os.path.exists(os.path.expanduser("~/ScreenBinder/data/is_crashed.json")):
            try:
                with open(os.path.expanduser("~/ScreenBinder/data/is_crashed.json")) as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def load_binds(self):
        if os.path.exists(os.path.expanduser("~/ScreenBinder/data/binds.json")):
            try:
                with open(os.path.expanduser("~/ScreenBinder/data/binds.json")) as f:
                    return json.load(f)
            except Exception as e:
                QtWidgets.QMessageBox.information(self, "", f"Error white loading binds.json:\n{e}\nTry to restart the app to fix")
                return {}
        return {}

    def save_binds(self):
        with open(os.path.expanduser("~/ScreenBinder/data/binds.json"), "w") as f:
            json.dump(self.binds, f, ensure_ascii=False, indent=4)

    def load_settings(self):
        d = {"theme": "dark", "font": "DIN Alternate", "size": 13}
        if os.path.exists(os.path.expanduser("~/ScreenBinder/data/settings.json")):
            try:
                with open(os.path.expanduser("~/ScreenBinder/data/settings.json")) as f:
                    return json.load(f)
            except Exception as e:
                QtWidgets.QMessageBox.information(self, "", f"Error white loading settings.json:\n{e}\nDefault settings will be loaded.")
                return d
        return d

    def save_settings(self):
        with open(os.path.expanduser("~/ScreenBinder/data/settings.json"), "w") as f:
            json.dump(self.settings, f, ensure_ascii=False, indent=4)

    def open_new_bind_window(self):
        self.win = NewBindWindow(self, self.main_font, self.settings)
        self.check_for_has_bind()

    def check_for_has_bind(self):
        if not self.win.isHidden():
            QtCore.QTimer.singleShot(100, self.check_for_has_bind)
        else:
            if self.win.new_bind != {} and self.win.name is not None:
                self.binds[self.win.name] = self.win.new_bind
                self.win.destroy()
                self.save_binds()
                self.refresh_signal.emit()

    def refresh_binds_display(self):
        while self.binds_layout.count():
            item = self.binds_layout.takeAt(0)
            w = item.widget()
            if w: w.deleteLater()

        self.hotkey_objs = []

        if self.binds == {}:
            self.btn_icon = QtWidgets.QPushButton(self.binds_menu)
            self.btn_icon.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/keyboard.svg"), color="#ffffff"))
            self.btn_icon.setIconSize(QtCore.QSize(50, 50))
            self.btn_icon.setGeometry(407, 160, 50, 50)
            self.btn_icon.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
            }
            QPushButton:hover {
                background-color: transparent;
                border: none;
            }
            """)

            f = QtGui.QFont(self.main_font)
            f.setPointSize(17)
            self.l = QtWidgets.QLabel(self.binds_menu)
            self.l.setText("You dont have any binds. Click '+ New bind' to create one.")
            self.l.setFont(f)
            self.l.setGeometry(QtCore.QRect(0, 0, 865, 450))
            self.l.setAlignment(QtCore.Qt.AlignCenter)
            return

        if self.l is not None and self.btn_icon is not None:
            self.l.deleteLater()
            self.btn_icon.deleteLater()
            self.l = None
            self.btn_icon = None

        frame_guide = QtWidgets.QFrame()
        frame_guide.setFixedSize(863, 30)
        frame_guide.setStyleSheet(f"background-color: {themes.get_color(self.theme, "BindFrame")}; border-radius: 10px;")

        guide_layout = QtWidgets.QHBoxLayout(frame_guide)
        guide_layout.setContentsMargins(0, 0, 0, 0)

        guide_name = QtWidgets.QLabel()
        guide_name.setFixedSize(150, 30)
        guide_name.setText("Name")
        guide_name.setFont(self.main_font)
        guide_name.setStyleSheet("background-color: transparent; color: #8f8f8f")

        guide_layout.addWidget(guide_name)

        guide_hotkey = QtWidgets.QLabel()
        guide_hotkey.setFixedSize(100, 30)
        guide_hotkey.setText("Hotkey")
        guide_hotkey.setFont(self.main_font)
        guide_hotkey.setStyleSheet("background-color: transparent; color: #8f8f8f")

        guide_layout.addWidget(guide_hotkey)

        guide_action = QtWidgets.QLabel()
        guide_action.setFixedSize(200, 30)
        guide_action.setText("Action")
        guide_action.setFont(self.main_font)
        guide_action.setStyleSheet("background-color: transparent; color: #8f8f8f")

        guide_layout.addWidget(guide_action)

        guide_used = QtWidgets.QLabel()
        guide_used.setFixedSize(70, 30)
        guide_used.setText("Used")
        guide_used.setFont(self.main_font)
        guide_used.setStyleSheet("background-color: transparent; color: #8f8f8f")

        guide_layout.addWidget(guide_used)

        guide_status = QtWidgets.QLabel()
        guide_status.setFixedSize(70, 30)
        guide_status.setText("Status")
        guide_status.setFont(self.main_font)
        guide_status.setStyleSheet("background-color: transparent; color: #8f8f8f")

        guide_layout.addWidget(guide_status)

        guide_btn_menu = QtWidgets.QLabel()
        guide_btn_menu.setFixedSize(30, 30)
        guide_btn_menu.setText("")
        guide_btn_menu.setStyleSheet("background-color: transparent;")

        guide_layout.addWidget(guide_btn_menu)

        self.binds_layout.addWidget(frame_guide)

        self.for_hotkeys = {}

        odd = True
        even = False

        for b in self.binds:
            print(b)

            action = str(self.binds.get(b).get("command"))

            bind = ""
            bind_list = self.binds.get(b).get("bind")
            bind_for_pynput = ""

            for letter in bind_list:
                if bind != "":
                    bind += f" + {letter}"
                else:
                    bind += f"{letter}"
                if bind_for_pynput != "":
                    if len(letter) >= 2:
                        bind_for_pynput += f"+<{letter}>"
                    else:
                        bind_for_pynput += f"+{letter}"
                else:
                    if len(letter) >= 2:
                        bind_for_pynput += f"<{letter}>"
                    else:
                        bind_for_pynput += f"{letter}"

            bind_for_pynput = bind_for_pynput.lower()

            bind_frame = QtWidgets.QFrame()
            bind_frame.setFixedSize(863, 50)

            if odd:
                bind_frame.setStyleSheet("background-color: transparent")
            if even:
                bind_frame.setStyleSheet(f"background-color: {themes.get_color(self.theme, 'BindFrame')}")

            frame_layout = QtWidgets.QHBoxLayout(bind_frame)
            frame_layout.setContentsMargins(0, 0, 0, 0)

            label_name = QtWidgets.QLabel(b)
            label_name.setFixedSize(150, 30)
            label_name.setFont(self.main_font)
            label_name.setToolTip(b)

            frame_layout.addWidget(label_name)

            frame_bind = QtWidgets.QFrame()
            frame_bind.setFixedSize(100, 30)
            frame_bind.setStyleSheet(f"background-color: {themes.get_color(self.theme, "QPushButton")}; border: 1px solid {themes.get_color(self.theme, "QPushButton:border")}; border-radius: 7px;")

            label_bind = tooltiplabel.InstantTooltipLabel(bind, bind, frame_bind)
            label_bind.setGeometry(0, 0, 100, 30)
            label_bind.setFont(self.main_font)
            label_bind.setAlignment(QtCore.Qt.AlignCenter)

            frame_layout.addWidget(frame_bind)

            action_frame = QtWidgets.QFrame()
            action_frame.setFixedSize(200, 50)
            action_frame.setStyleSheet("background-color: transparent")

            frame_icon = QtWidgets.QFrame(action_frame)
            frame_icon.setGeometry(0, 10, 30, 30)
            frame_icon.setStyleSheet(f"background-color: {themes.get_color(self.theme, "QPushButton")}; border: 1px solid {themes.get_color(self.theme, "QPushButton:border")}; border-radius: 7px;")

            btn_icon = QtWidgets.QPushButton(frame_icon)
            btn_icon.setGeometry(0, 0, 30, 30)
            btn_icon.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
            }
            QPushButton:hover {
                background-color: transparent;
                border: none;
            }
            """)

            if action == "Open file":
                btn_icon.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/file.svg"), color="#ffffff"))
            elif action == "Open folder":
                btn_icon.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/folder-open.svg"), color="#ffffff"))
            elif action == "Write command in terminal / cmd":
                btn_icon.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/terminal.svg"), color="#ffffff"))
            elif action == "Move mouse":
                btn_icon.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/mouse-pointer-2.svg"), color="#ffffff"))
            elif action == "Shutdown device":
                btn_icon.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/power.svg"), color="#ffffff"))
            elif action == "Reboot device":
                btn_icon.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/rotate-ccw.svg"), color="#ffffff"))
            elif action == "Exit current user":
                btn_icon.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/log-out.svg"), color="#ffffff"))
            elif action == "Disable / Enable Wi-Fi":
                btn_icon.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/wifi.svg"), color="#ffffff"))
            elif action == "Volume up":
                btn_icon.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/volume-2.svg"), color="#ffffff"))
            elif action == "Volume down":
                btn_icon.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/volume-1.svg"), color="#ffffff"))

            label_action_name = QtWidgets.QLabel(action_frame)
            label_action_name.setGeometry(35, 7, 150, 20)
            label_action_name.setText(action)
            label_action_name.setFont(self.main_font)

            if action == "Open file" or action == "Open folder":
                subname = str(self.binds.get(b).get("path"))
                if len(subname) >= 17:
                    subname = subname[:17]
                    subname += "..."
                label_action_subname = tooltiplabel.InstantTooltipLabel(subname, str(self.binds.get(b).get("path")), action_frame)
                label_action_subname.setGeometry(35, 22, 150, 20)
                label_action_subname.setFont(self.main_font)
                label_action_subname.setStyleSheet("background-color: transparent; color: #8f8f8f")

            if action == "Write command in terminal / cmd":
                subname = str(self.binds.get(b).get("cmd"))
                if len(subname) >= 17:
                    subname = subname[:17]
                    subname += "..."
                label_action_subname = tooltiplabel.InstantTooltipLabel(subname, str(self.binds.get(b).get("cmd")), action_frame)
                label_action_subname.setGeometry(35, 22, 150, 20)
                label_action_subname.setFont(self.main_font)
                label_action_subname.setStyleSheet("background-color: transparent; color: #8f8f8f")

            if action == "Volume up" or action == "Volume down":
                label_action_subname = QtWidgets.QLabel(action_frame)
                label_action_subname.setGeometry(35, 22, 150, 20)
                label_action_subname.setText(f"By {self.binds.get(b).get('percent')}%")
                label_action_subname.setFont(self.main_font)
                label_action_subname.setStyleSheet("background-color: transparent; color: #8f8f8f")

            if action == "Move mouse":
                label_action_subname = QtWidgets.QLabel(action_frame)
                label_action_subname.setGeometry(35, 22, 150, 20)
                label_action_subname.setText(f"X: {self.binds.get(b).get('x')} · Y: {self.binds.get(b).get('y')}")
                label_action_subname.setFont(self.main_font)
                label_action_subname.setStyleSheet("background-color: transparent; color: #8f8f8f")

            if action == "Shutdown device" or action == "Reboot device" or action == "Exit current user" or action == "Disable / Enable Wi-Fi" or action == "Disable / Enable Bluetooth":
                label_action_name.setGeometry(35, 16, 150, 20)

            frame_layout.addWidget(action_frame)

            label_times_used = QtWidgets.QLabel()
            label_times_used.setFixedSize(60, 30)
            label_times_used.setText(f"  {self.binds.get(b).get('used')}")
            label_times_used.setFont(self.main_font)

            frame_layout.addWidget(label_times_used)

            frame_status = QtWidgets.QFrame()
            frame_status.setFixedSize(80, 30)
            if str(self.binds.get(b).get("status")) == "Enabled":
                frame_status.setStyleSheet(f"background-color: {themes.get_color(self.theme, "Status")}; border: none; border-radius: 7px")
            else:
                frame_status.setStyleSheet(f"background-color: {themes.get_color(self.theme, "QPushButton")}; border: 1px solid {themes.get_color(self.theme, "QPushButton:border")}; border-radius: 7px")

            label_status = QtWidgets.QLabel(frame_status)
            label_status.setGeometry(0, 0, 80, 30)
            label_status.setText(str(self.binds.get(b).get("status")))
            label_status.setFont(self.main_font)
            label_status.setAlignment(QtCore.Qt.AlignCenter)

            frame_layout.addWidget(frame_status)

            def open_bind_config_menu(n):
                config_popup = popup.ConfigPopup(self.main_font, self.settings, self.get_config_action, str(self.binds.get(n).get("status")), n)
                config_popup.move(QtGui.QCursor.pos())
                config_popup.show()

            btn_menu = QtWidgets.QPushButton()
            btn_menu.setFixedSize(30, 30)
            btn_menu.setIcon(svg.get_svg(rsc.get_asset_file("assets/svg/ellipsis.svg"), color="#ffffff"))
            btn_menu.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
            btn_menu.clicked.connect(lambda checked, n=b: open_bind_config_menu(n))
            btn_menu.setStyleSheet(f"""
            QPushButton {{
                background-color: {themes.get_color(self.theme, "QPushButton")};
                color: white;
                border-radius: 10px;
                border: 1px solid {themes.get_color(self.theme, "QPushButton:border")};;
            }}
            QPushButton:hover {{
                background-color: {themes.get_color(self.theme, "QPushButton:hover")};
            }}
            """)

            frame_layout.addWidget(btn_menu)

            self.binds_layout.addWidget(bind_frame)

            val = None

            if action == "Open file" or action == "Open folder":
                val = self.binds.get(b).get("path")
            elif action == "Write command in terminal / cmd":
                val = self.binds.get(b).get("cmd")
            elif action == "Move mouse":
                val = (self.binds.get(b).get("x"), self.binds.get(b).get("y"))
            elif action == "Volume up" or action == "Volume down":
                val = self.binds.get(b).get("percent")

            if self.binds.get(b).get("status") == "Enabled":
                self.create_executor(bind_for_pynput, action, val, b)

            if odd:
                odd = False
                even = True
            elif even:
                even = False
                odd = True

        self.binds_layout.addStretch()
        self.binds_menu.setUpdatesEnabled(True)
        self.binds_menu.viewport().update()

        new_objs = []
        for combo, fn in self.for_hotkeys.items():
            try:
                new_objs.append(pynput.keyboard.HotKey(pynput.keyboard.HotKey.parse(combo), fn))
            except ValueError as e:
                print(f"bad hotkey {combo}: {e}")
        self.hotkey_objs = new_objs

    def create_executor(self, bind, action, value, name):
        if action == "Open file" or action == "Open folder":
            if getos.os() == "Darwin":
                self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), subprocess.Popen(["open", value]))
            else:
                self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), os.startfile(value))
        elif action == "Write command in terminal / cmd":
            self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), os.system(value))
        elif action == "Move mouse":
            self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), pyautogui.moveTo(value[0], value[1], 0))
        elif action == "Volume up":
            if getos.os() == "Darwin":
                self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), subprocess.run(["osascript", "-e", f"set volume output volume ((output volume of (get volume settings)) + {value})"]))
            else:
                new = int(65536 / value)
                self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), subprocess.run([rsc.get_asset_file("assets/nircmd/nircmd.exe"), "changesysvolume", f"{new}"]))
        elif action == "Volume down":
            if getos.os() == "Darwin":
                self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), subprocess.run(["osascript", "-e", f"set volume output volume ((output volume of (get volume settings)) - {value})"]))
            else:
                new = int(65536 / value)
                self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), subprocess.run([rsc.get_asset_file("assets/nircmd/nircmd.exe"), "changesysvolume", f"{-new}"]))
        elif action == "Shutdown device":
            if getos.os() == "Windows":
                self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), os.system("shutdown /s /t 0"))
            else:
                self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), subprocess.run(["osascript", "-e", 'tell application "System Events" to shut down']))
        elif action == "Reboot device":
            if getos.os() == "Windows":
                self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), os.system("shutdown /r /t 0"))
            else:
                self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), subprocess.run(["osascript", "-e", 'tell application "System Events" to restart']))
        elif action == "Exit current user":
            if getos.os() == "Windows":
                self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), ctypes.windll.user32.LockWorkStation())
            else:
                self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), subprocess.run(["osascript", "-e", 'tell application "System Events" to keystroke "q" using {control down, command down}']))
        elif action == "Disable / Enable Wi-Fi":
            if getos.os() == "Windows":
                self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), asyncio.run(toggle_wifi()))
            else:
                self.for_hotkeys[bind] = lambda: (self.increase_used_value(name), self.disable_enable_wifi_macos())

    def disable_enable_wifi_macos(self):
        if subprocess.run(["networksetup", "-getairportpower", "en0"], capture_output=True, text=True).stdout.strip() == "Wi-Fi Power (en0): On":
            subprocess.Popen(["networksetup", "-setairportpower", "en0", "off"])
        elif subprocess.run(["networksetup", "-getairportpower", "en0"], capture_output=True, text=True).stdout.strip() == "Wi-Fi Power (en0): Off":
            subprocess.Popen(["networksetup", "-setairportpower", "en0", "on"])

    def increase_used_value(self, name):
        self.binds[name]["used"] += 1
        self.save_binds()
        self.refresh_signal.emit()

    def start_listener(self):
        self.hotkey_objs = getattr(self, "hotkey_objs", [])
        if getos.os() == "Darwin":
            import permissions as perm
            if perm.input_monitoring_status() != "granted" or not perm.accessibility_granted():
                print("Listener not started: missing permissions")
                self.listener = None
                return

        self.listener = pynput.keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release,
        )
        self.listener.daemon = True
        self.listener.start()

    def _on_press(self, key):
        key = self.listener.canonical(key)
        for hk in self.hotkey_objs:
            hk.press(key)

    def _on_release(self, key):
        key = self.listener.canonical(key)
        for hk in self.hotkey_objs:
            hk.release(key)

    def get_config_action(self, action, name):
        if action == "Disable":
            self.binds[name]["status"] = "Disabled"
            self.save_binds()
            self.refresh_signal.emit()
        if action == "Enable":
            self.binds[name]["status"] = "Enabled"
            self.save_binds()
            self.refresh_signal.emit()
        if action == "Delete":
            if QtWidgets.QMessageBox.question(self, "", f"Are you sure want to delete bind '{name}'?", QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No) == QtWidgets.QMessageBox.Yes:
                self.binds.pop(name)
                self.save_binds()
                self.refresh_signal.emit()

    def create_tray(self):
        self.tray = QtWidgets.QSystemTrayIcon(self)
        icon = QtGui.QIcon(rsc.get_asset_file("assets/icons/tray-icon.png"))

        self.tray.setIcon(icon)
        self.tray.setToolTip("ScreenBinder")
        self.tray_menu = QtWidgets.QMenu()

        self.show_action = self.tray_menu.addAction("Show")
        self.hide_action = self.tray_menu.addAction("Hide")

        self.tray_menu.addSeparator()

        self.exit_action = self.tray_menu.addAction("Exit")
        self.show_action.triggered.connect(self.show_window)
        self.hide_action.triggered.connect(self.hide_window)
        self.exit_action.triggered.connect(self.exit_application)

        self.tray.setContextMenu(self.tray_menu)
        self.tray.activated.connect(self.tray_activated)

        self.tray.show()

    def show_window(self):
        self.show()
        self.setWindowState(
            self.windowState() & ~QtCore.Qt.WindowMinimized
        )
        self.activateWindow()
        self.raise_()

        if getos.os() == "Darwin":
            from AppKit import NSApplication, NSApplicationActivateIgnoringOtherApps
            try:
                NSApplication.sharedApplication().activateIgnoringOtherApps_(True)
            except:
                pass

    def hide_window(self):
        self.hide()

    def exit_application(self):
        self.tray.hide()
        self.tray = None
        QtWidgets.QApplication.quit()
        sys.exit(0)

    def tray_activated(self, reason):
        if reason == QtWidgets.QSystemTrayIcon.DoubleClick:
            self.show_window()

    def closeEvent(self, event):
        self.hide()
        event.ignore()
