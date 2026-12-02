
import subprocess
import os
import platform
from helpers import themes
from PyQt5 import QtCore, QtGui, QtWidgets

class LastCrashedWindow(QtWidgets.QDialog):
    def __init__(self, parent, settings):
        super(LastCrashedWindow, self).__init__(parent)

        self.setFixedSize(320, 160)
        self.setWindowTitle("Crashed")
        self.setModal(True)
        self.setStyleSheet(f"""
        QDialog {{
            background-color: {themes.get_color(settings.get("theme"), "QMainWindow")}
        }}
        """)

        self.ui()
        self.show()

    def ui(self):
        l = QtWidgets.QLabel(self)
        l.setGeometry(QtCore.QRect(0, 10, 320, 20))
        l.setText("App crashed last time you opened it.")
        l.setAlignment(QtCore.Qt.AlignCenter)

        l2 = QtWidgets.QLabel(self)
        l2.setGeometry(QtCore.QRect(0, 30, 320, 30))
        l2.setText("Do you want to open crashlog folder?")
        l2.setAlignment(QtCore.Qt.AlignCenter)

        btn = QtWidgets.QPushButton(self)
        btn.setGeometry(QtCore.QRect(35, 70, 250, 30))
        btn.setText("Open crashlog folder")
        btn.clicked.connect(self.open_crashlogs)

        btn2 = QtWidgets.QPushButton(self)
        btn2.setGeometry(QtCore.QRect(35, 105, 250, 30))
        btn2.setText("Close")
        btn2.clicked.connect(self.close)

    def open_crashlogs(self):
        if platform.system() == "Windows":
            os.startfile(os.path.expanduser("~/ScreenBinder/crashlogs"))
        else:
            subprocess.run(["open", os.path.expanduser("~/ScreenBinder/crashlogs")])