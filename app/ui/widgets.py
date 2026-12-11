from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel, QProgressBar
from PySide6.QtCore import Qt

class MetricCard(QFrame):
    def __init__(self, title, value="—", detail=""):
        super().__init__(); self.setObjectName("card")
        self.title = QLabel(title); self.title.setObjectName("muted")
        self.value = QLabel(value); self.value.setObjectName("metric")
        self.detail = QLabel(detail); self.detail.setObjectName("muted"); self.detail.setWordWrap(True)
        self.bar = QProgressBar(); self.bar.setRange(0, 100); self.bar.setTextVisible(False); self.bar.setFixedHeight(5)
        layout = QVBoxLayout(self); layout.setContentsMargins(18, 16, 18, 16); layout.setSpacing(8)
        layout.addWidget(self.title); layout.addWidget(self.value); layout.addWidget(self.detail); layout.addWidget(self.bar)
    def update_metric(self, value, detail="", progress=None):
        self.value.setText(str(value)); self.detail.setText(detail)
        self.bar.setVisible(progress is not None)
        if progress is not None: self.bar.setValue(max(0, min(100, int(progress))))
