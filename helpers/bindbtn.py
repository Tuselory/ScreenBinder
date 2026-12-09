
# Class for bind button
# I didnt use gemini for this trust

from PyQt5 import QtWidgets, QtCore, QtGui
import getos

class BindButton(QtWidgets.QPushButton):
    combinationChanged = QtCore.pyqtSignal(list)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.saved_combination = []
        self.is_recording = False
        self.currently_held = set()
        self.recorded_sequence = []

        self.setFocusPolicy(QtCore.Qt.StrongFocus)
        self.clicked.connect(self.start_recording)

    def start_recording(self):
        self.is_recording = True
        self.currently_held.clear()
        self.recorded_sequence.clear()
        self.setText("Press key or key sequence...")
        self.setFocus()

    def keyPressEvent(self, event):
        if not self.is_recording or event.isAutoRepeat():
            super().keyPressEvent(event)
            return

        key_name = self.get_key_representation(event)
        if key_name:
            self.currently_held.add(key_name)

            if key_name not in self.recorded_sequence and len(self.recorded_sequence) < 4:
                self.recorded_sequence.append(key_name)

            self.setText(" + ".join(self.recorded_sequence))

    def keyReleaseEvent(self, event):
        if not self.is_recording or event.isAutoRepeat():
            super().keyReleaseEvent(event)
            return

        key_name = self.get_key_representation(event)
        if key_name in self.currently_held:
            self.currently_held.remove(key_name)

        if len(self.currently_held) == 0 and len(self.recorded_sequence) > 0:
            self.finish_recording()

    def get_key_representation(self, event):
        key = event.key()
        if getos.os() == "Darwin":
            special_keys = {
                QtCore.Qt.Key_Control: "Cmd",
                QtCore.Qt.Key_Shift: "Shift",
                QtCore.Qt.Key_Alt: "Alt",
                QtCore.Qt.Key_Meta: "Ctrl",
                QtCore.Qt.Key_Super_L: "Ctrl",
                QtCore.Qt.Key_Super_R: "Ctrl",
                QtCore.Qt.Key_Escape: "Esc",
                QtCore.Qt.Key_Return: "Enter",
                QtCore.Qt.Key_Enter: "Enter",
                QtCore.Qt.Key_Space: "Space",
                QtCore.Qt.Key_Backtab: "Tab",
                QtCore.Qt.Key_Tab: "Tab",
                QtCore.Qt.Key_Backspace: "Backspace",
                QtCore.Qt.Key_Delete: "Delete",
                QtCore.Qt.Key_Insert: "Insert",
                QtCore.Qt.Key_Home: "Home",
                QtCore.Qt.Key_End: "End",
                QtCore.Qt.Key_PageUp: "PageUp",
                QtCore.Qt.Key_PageDown: "PageDown",
                QtCore.Qt.Key_Up: "Up",
                QtCore.Qt.Key_Down: "Down",
                QtCore.Qt.Key_Left: "Left",
                QtCore.Qt.Key_Right: "Right",
            }
        else:
            special_keys = {
                QtCore.Qt.Key_Control: "Ctrl",
                QtCore.Qt.Key_Shift: "Shift",
                QtCore.Qt.Key_Alt: "Alt",
                QtCore.Qt.Key_Meta: "Win",
                QtCore.Qt.Key_Super_L: "Ctrl",
                QtCore.Qt.Key_Super_R: "Ctrl",
                QtCore.Qt.Key_Escape: "Esc",
                QtCore.Qt.Key_Return: "Enter",
                QtCore.Qt.Key_Enter: "Enter",
                QtCore.Qt.Key_Space: "Space",
                QtCore.Qt.Key_Backtab: "Tab",
                QtCore.Qt.Key_Tab: "Tab",
                QtCore.Qt.Key_Backspace: "Backspace",
                QtCore.Qt.Key_Delete: "Delete",
                QtCore.Qt.Key_Insert: "Insert",
                QtCore.Qt.Key_Home: "Home",
                QtCore.Qt.Key_End: "End",
                QtCore.Qt.Key_PageUp: "PageUp",
                QtCore.Qt.Key_PageDown: "PageDown",
                QtCore.Qt.Key_Up: "Up",
                QtCore.Qt.Key_Down: "Down",
                QtCore.Qt.Key_Left: "Left",
                QtCore.Qt.Key_Right: "Right",
            }
        if key in special_keys:
            return special_keys[key]

        text = event.text()
        if text and text.isprintable() and text not in ('\t', '\r', '\n'):
            return text.upper()

        seq = QtGui.QKeySequence(key)
        s = seq.toString()
        if s:
            return s.upper()

        return ""

    def finish_recording(self):
        self.is_recording = False
        self.saved_combination = list(self.recorded_sequence)

        combo_str = " + ".join(self.saved_combination)
        self.setText(f"[{combo_str}]")

        self.combinationChanged.emit(self.saved_combination)
        print(f"Saved: {self.saved_combination}")
