
# App version: 1.0.0
# Developed by Tuseloryy
# Python 3.12.0

import os
import sys
import json
import datetime
import traceback
import getos
from PyQt5 import QtWidgets, QtCore
from windows import mainwin

window = None

def crash_handler(exc_type, exc_value, exc_traceback):
    QtWidgets.QMessageBox.information(window, "FATAL", "App crashed.\nCheck ~/ScreenBinder/crashlogs")

    n = f"Crashlog-{datetime.datetime.now().strftime('%Y-%m-%d-%H.%M.%S')}"

    with open(os.path.expanduser("~/ScreenBinder/data/is_crashed.json"), "w", encoding="utf-8") as f:
        json.dump({"last_time_crashed": True}, f, ensure_ascii=False, indent=4)

    crash = f"""
----ScreenBinder Crashlog----

Crash time: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Message:

{''.join(traceback.format_exception(exc_type, exc_value, exc_traceback))}
"""
    with open(os.path.expanduser(f"~/ScreenBinder/crashlogs/{n}.txt"), "w", encoding="utf-8") as f:
        f.write(crash)
    sys.exit(1)

def create_warn():
    with open(os.path.expanduser("~/ScreenBinder/warning.txt"), "w", encoding="utf-8") as f:
        f.write("""
Warning:
Any changes to this folder can make ScreenBinder app impossible to open.
All your binds saved in data/binds.json.
If you will change data in binds.json or any other .json file, app can become impossible to open.
If you already made changes and app dont want to open, delete this folder.
DELETING THIS FOLDER MEANS THAT ALL YOUR DATA AND BINDS WILL BE LOST.""")

def main():
    global window

    app = QtWidgets.QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    try:
        if not os.path.exists(os.path.expanduser("~/ScreenBinder")):
            os.mkdir(os.path.expanduser("~/ScreenBinder"))
        if not os.path.exists(os.path.expanduser("~/ScreenBinder/crashlogs")):
            os.mkdir(os.path.expanduser("~/ScreenBinder/crashlogs"))
        if not os.path.exists(os.path.expanduser("~/ScreenBinder/data")):
            os.mkdir(os.path.expanduser("~/ScreenBinder/data"))
        try:
            if not os.path.exists(os.path.expanduser("~/ScreenBinder/warning.txt")):
                create_warn()
        except:
            pass
    except Exception as e:
        QtWidgets.QMessageBox.information(None, "Error", f"Error while creating folders:\n{e}\nTry to fix by writing in terminal / cmd:\nmkdir ~/ScreenBinder ~/ScreenBinder/crashlogs ~/ScreenBinder/data")
        sys.exit(0)

    window = mainwin.MainWindow()

    def on_application_state_changed(state):
        if getos.os() == "Darwin":
            if state == QtCore.Qt.ApplicationActive:
                if window.isHidden():
                    QtCore.QTimer.singleShot(0, window.show_window)

    app.applicationStateChanged.connect(on_application_state_changed)
    # sys.excepthook = crash_handler
    sys.exit(app.exec_())

if __name__ == '__main__':
    SystemExit(main())
