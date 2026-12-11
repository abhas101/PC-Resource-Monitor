from PySide6.QtWidgets import QApplication,QMainWindow,QWidget,QHBoxLayout,QVBoxLayout,QFrame,QLabel,QPushButton,QStackedWidget,QSystemTrayIcon,QMessageBox
from PySide6.QtCore import Qt,QSettings
from PySide6.QtGui import QFont
from ..config import APP_NAME,APP_VERSION,DEFAULT_REFRESH_MS,HISTORY_POINTS,data_dir
from ..core.monitor import MonitorWorker
from ..services.database import HistoryStore
from .dashboard import Dashboard
from .pages.detail_page import DetailPage
from .pages.settings_page import SettingsPage
from .tray import Tray,app_icon

STYLE='''QMainWindow{background:#0d1117;color:#e6edf3;font-family:"Segoe UI"}QWidget{background:transparent;color:#e6edf3;font-family:"Segoe UI"}#centralContainer{background:#0d1117}#sidebar{background:#10161f;border-right:1px solid #26303b}#card{background:#151d27;border:1px solid #26303b;border-radius:12px}#muted{color:#94a3b8;font-size:12px}#metric{font-size:24px;font-weight:600;color:#f3f7fb}#heading{font-size:24px;font-weight:600;padding:6px 0}QPushButton{background:transparent;border:0;border-radius:8px;color:#aebccc;text-align:left;padding:10px 12px}QPushButton:hover,QPushButton:checked{background:#1a2b3c;color:#73b7ff}QProgressBar{background:#202a35;border:0;border-radius:2px}QProgressBar::chunk{background:#4da3ff;border-radius:2px}QLineEdit,QSpinBox,QComboBox,QTableWidget{background:#111821;border:1px solid #293644;border-radius:6px;padding:7px;color:#e6edf3}QHeaderView::section{background:#18222e;color:#b8c7d8;padding:7px;border:0}'''

class MainWindow(QMainWindow):
    sections=['Dashboard','CPU','Memory','GPU','Disk','Network','Processes','System','Settings','About']
    def __init__(self,start_minimized=False):
        super().__init__(); self.settings=QSettings('OpenAI','PCResourceMonitor'); self.minimize_to_tray=self.settings.value('minimize_to_tray',True,type=bool); self._exiting=False
        self.setWindowTitle(f'{APP_NAME} {APP_VERSION}'); self.setWindowIcon(app_icon()); self.resize(1180,760); self.setMinimumSize(850,560); self.setStyleSheet(STYLE)
        root=QWidget(); root.setObjectName('centralContainer'); row=QHBoxLayout(root); row.setContentsMargins(0,0,0,0); row.setSpacing(0); self.setCentralWidget(root)
        sidebar=QFrame(); sidebar.setObjectName('sidebar'); sidebar.setFixedWidth(196); side=QVBoxLayout(sidebar); side.setContentsMargins(14,20,14,14)
        brand=QLabel('◈  PC Resource\n     Monitor'); brand.setStyleSheet('font-size:16px;font-weight:600;color:#e6edf3;padding:6px 4px 18px'); side.addWidget(brand)
        self.stack=QStackedWidget(); self.pages={}; self.buttons={}
        self.pages['Dashboard']=Dashboard(); self.stack.addWidget(self.pages['Dashboard'])
        for name in self.sections[1:-2]: self.pages[name]=DetailPage(name); self.stack.addWidget(self.pages[name])
        self.pages['Settings']=SettingsPage(self.settings); self.stack.addWidget(self.pages['Settings'])
        self.pages['About']=QLabel(f'<h2>PC Resource Monitor</h2><p>Version {APP_VERSION}</p><p>Native Windows monitoring. No telemetry.</p><p>Developer: abhas101</p>'); self.pages['About'].setAlignment(Qt.AlignmentFlag.AlignCenter); self.stack.addWidget(self.pages['About'])
        for index,name in enumerate(self.sections):
            button=QPushButton(('▦  ' if name=='Dashboard' else '•  ')+name); button.setCheckable(True); button.clicked.connect(lambda checked,n=name:self.navigate(n)); side.addWidget(button); self.buttons[name]=button
        side.addStretch(); side.addWidget(QLabel('LOCAL MONITORING · 1.0.0',objectName='muted'))
        row.addWidget(sidebar); content=QWidget(); col=QVBoxLayout(content); col.setContentsMargins(24,14,24,20); col.setSpacing(12)
        top=QHBoxLayout(); title=QLabel(APP_NAME); title.setStyleSheet('font-size:15px;font-weight:600'); top.addWidget(title); top.addStretch(); self.status=QLabel('● Starting'); self.status.setStyleSheet('color:#54d6a1'); top.addWidget(self.status); settings_button=QPushButton('⚙'); settings_button.setFixedWidth(36); settings_button.clicked.connect(lambda:self.navigate('Settings')); top.addWidget(settings_button); col.addLayout(top); col.addWidget(self.stack,1); row.addWidget(content,1)
        self.buttons['Dashboard'].setChecked(True); self.history=HistoryStore(data_dir()/'history.sqlite3',self.settings.value('retention_days',7,type=int))
        self.worker=MonitorWorker(self.settings.value('refresh_ms',DEFAULT_REFRESH_MS,type=int)); self.worker.snapshot.connect(self.on_snapshot); self.worker.failed.connect(self.on_error)
        self.worker.start(); self.tray=Tray(self)
        self.pages['Settings'].refresh_changed.connect(self.worker.set_interval); self.pages['Settings'].refresh_changed.connect(lambda v:self.settings.setValue('refresh_ms',v))
        self.pages['Settings'].tray_changed.connect(self._tray_setting); self.pages['Settings'].retention_changed.connect(self._retention)
        self.start_minimized = start_minimized or self.settings.value('start_minimized',False,type=bool)
        if self.start_minimized: self.hide()
    def navigate(self,name):
        self.stack.setCurrentWidget(self.pages[name]);
        for key,b in self.buttons.items(): b.setChecked(key==name)
    def on_snapshot(self,data):
        self.status.setText('● Monitoring'); self.pages['Dashboard'].update_data(data)
        page=self.stack.currentWidget()
        if hasattr(page,'update_data'): page.update_data(data)
        self.history.add(data)
    def on_error(self,message): self.status.setText('● Partial data'); self.status.setToolTip(message)
    def toggle_monitoring(self):
        paused=not self.worker._paused; self.worker.set_paused(paused); self.tray.pause_action.setText('Resume Monitoring' if paused else 'Pause Monitoring'); self.status.setText('● Paused' if paused else '● Monitoring')
    def restore(self): self.showNormal(); self.raise_(); self.activateWindow(); self.navigate('Dashboard')
    def _tray_setting(self,value): self.minimize_to_tray=value
    def _retention(self,value):
        self.history.retention_days=value
    def closeEvent(self,event):
        if self.minimize_to_tray and self.tray.isVisible() and not self._exiting: self.hide(); event.ignore()
        else: self.exit_app(); event.accept()
    def exit_app(self):
        if self._exiting:return
        self._exiting=True; self.tray.hide(); self.worker.stop(); self.close(); QApplication.quit()
