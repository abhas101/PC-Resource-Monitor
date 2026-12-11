from PySide6.QtWidgets import QSystemTrayIcon,QMenu
from PySide6.QtGui import QIcon,QPixmap,QPainter,QColor,QBrush
from PySide6.QtCore import Qt

def app_icon():
    pix=QPixmap(64,64); pix.fill(Qt.GlobalColor.transparent); painter=QPainter(pix); painter.setRenderHint(QPainter.RenderHint.Antialiasing); painter.setBrush(QBrush(QColor('#4da3ff'))); painter.setPen(Qt.PenStyle.NoPen); painter.drawRoundedRect(5,5,54,54,14,14); painter.setPen(QColor('white')); painter.drawText(pix.rect(),Qt.AlignmentFlag.AlignCenter,'PR'); painter.end(); return QIcon(pix)

class Tray(QSystemTrayIcon):
    def __init__(self,window):
        super().__init__(app_icon(),window); self.window=window; self.setToolTip('PC Resource Monitor')
        menu=QMenu(); open_action=menu.addAction('Open Dashboard'); open_action.triggered.connect(window.restore)
        self.pause_action=menu.addAction('Pause Monitoring'); self.pause_action.triggered.connect(window.toggle_monitoring)
        menu.addSeparator(); menu.addAction('Exit',window.exit_app); self.setContextMenu(menu); self.activated.connect(self._activated); self.show()
    def _activated(self,reason):
        if reason in (QSystemTrayIcon.ActivationReason.Trigger,QSystemTrayIcon.ActivationReason.DoubleClick): self.window.restore()
