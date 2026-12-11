from collections import deque
import pyqtgraph as pg
from PySide6.QtWidgets import QWidget, QVBoxLayout

class HistoryChart(QWidget):
    def __init__(self, title, colors=("#4da3ff",)):
        super().__init__(); self.values = [deque(maxlen=120) for _ in colors]
        self.plot = pg.PlotWidget(); self.plot.setBackground("#111821"); self.plot.setTitle(title, color="#dce6f2")
        self.plot.showGrid(x=True, y=True, alpha=.16); self.plot.setYRange(0, 100); self.plot.setLabel("left", "Percent")
        self.curves = [self.plot.plot(pen=pg.mkPen(c, width=2)) for c in colors]
        layout = QVBoxLayout(self); layout.setContentsMargins(0, 0, 0, 0); layout.addWidget(self.plot)
    def push(self, *values):
        for series, value in zip(self.values, values): series.append(value)
        for curve, series in zip(self.curves, self.values): curve.setData(list(series))
