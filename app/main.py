import sys
from PySide6.QtWidgets import QApplication,QSystemTrayIcon,QMessageBox
from PySide6.QtCore import QTimer
from .config import APP_NAME,APP_VERSION
from .ui.main_window import MainWindow

def main():
    app=QApplication(sys.argv); app.setApplicationName(APP_NAME); app.setApplicationVersion(APP_VERSION); app.setQuitOnLastWindowClosed(False)
    if not QSystemTrayIcon.isSystemTrayAvailable():
        QMessageBox.critical(None,APP_NAME,'Windows system tray is unavailable. The application cannot provide its normal close behavior.')
    window=MainWindow('--start-minimized' in sys.argv)
    if not window.start_minimized: window.show()
    smoke = next((arg.split('=', 1)[1] for arg in sys.argv if arg.startswith('--smoke-test-ms=')), None)
    if smoke is not None:
        QTimer.singleShot(max(100, int(smoke)), window.exit_app)
    return app.exec()

if __name__=='__main__': raise SystemExit(main())
