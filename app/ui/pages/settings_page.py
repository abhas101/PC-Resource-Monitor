from PySide6.QtWidgets import QWidget,QVBoxLayout,QLabel,QFormLayout,QSpinBox,QCheckBox,QComboBox,QMessageBox
from PySide6.QtCore import Signal
from ...config import MIN_REFRESH_MS,MAX_REFRESH_MS

class SettingsPage(QWidget):
    refresh_changed=Signal(int); tray_changed=Signal(bool); startup_changed=Signal(bool); retention_changed=Signal(int)
    def __init__(self,settings):
        super().__init__(); self.settings=settings; layout=QVBoxLayout(self); title=QLabel('Settings'); title.setObjectName('heading'); layout.addWidget(title); form=QFormLayout(); layout.addLayout(form); layout.addStretch(1)
        self.refresh=QSpinBox(); self.refresh.setRange(MIN_REFRESH_MS,MAX_REFRESH_MS); self.refresh.setSingleStep(250); self.refresh.setSuffix(' ms'); self.refresh.setValue(settings.value('refresh_ms',1000,type=int)); self.refresh.valueChanged.connect(self.refresh_changed)
        self.tray=QCheckBox('Minimize to tray when closing'); self.tray.setChecked(settings.value('minimize_to_tray',True,type=bool)); self.tray.toggled.connect(self._tray)
        self.minimized=QCheckBox('Start minimized to tray'); self.minimized.setChecked(settings.value('start_minimized',False,type=bool)); self.minimized.toggled.connect(lambda v: settings.setValue('start_minimized',v))
        self.startup=QCheckBox('Launch on Windows startup'); self.startup.setChecked(settings.value('launch_at_startup',False,type=bool)); self.startup.toggled.connect(self._startup)
        self.retention=QSpinBox(); self.retention.setRange(1,365); self.retention.setSuffix(' days'); self.retention.setValue(settings.value('retention_days',7,type=int)); self.retention.valueChanged.connect(lambda v:(settings.setValue('retention_days',v),self.retention_changed.emit(v)))
        self.theme=QComboBox(); self.theme.addItems(['Dark']); self.theme.setEnabled(False)
        form.addRow('Refresh interval',self.refresh); form.addRow('Window behavior',self.tray); form.addRow('',self.minimized); form.addRow('Startup',self.startup); form.addRow('History retention',self.retention); form.addRow('Theme',self.theme)
        note=QLabel('History stays on this PC. No data is sent anywhere. Startup configuration writes a per-user Windows Run entry.'); note.setWordWrap(True); note.setObjectName('muted'); layout.addWidget(note)
    def _tray(self,value): self.settings.setValue('minimize_to_tray',value); self.tray_changed.emit(value)
    def _startup(self,value):
        try:
            from ..startup import configure_startup
            configure_startup(value)
            self.settings.setValue('launch_at_startup',value); self.startup_changed.emit(value)
        except OSError as exc:
            self.startup.blockSignals(True); self.startup.setChecked(not value); self.startup.blockSignals(False)
            QMessageBox.warning(self,'Startup setting failed',str(exc))
