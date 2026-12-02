from PyQt5 import QtWidgets, QtGui

class InstantTooltipLabel(QtWidgets.QLabel):
    def __init__(self, text="", tooltip="", parent=None):
        super().__init__(text, parent)
        self.setToolTip(tooltip)

    def enterEvent(self, event):
        QtWidgets.QToolTip.showText(
            QtGui.QCursor.pos(),
            self.toolTip(),
            self
        )
        super().enterEvent(event)

    def leaveEvent(self, event):
        QtWidgets.QToolTip.hideText()
        super().leaveEvent(event)