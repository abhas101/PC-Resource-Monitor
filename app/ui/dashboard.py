from PySide6.QtWidgets import QWidget, QGridLayout, QVBoxLayout, QLabel
from .widgets import MetricCard
from .charts import HistoryChart
from ..utils.formatting import bytes_human, speed_human, duration_human

class Dashboard(QWidget):
    def __init__(self):
        super().__init__(); self.cards = {}
        layout = QVBoxLayout(self); layout.setSpacing(14)
        heading = QLabel("Overview"); heading.setObjectName("heading"); layout.addWidget(heading)
        grid = QGridLayout(); grid.setSpacing(12)
        for index, key in enumerate(("CPU", "Memory", "GPU", "Disk", "Network", "System")):
            card = MetricCard(key); self.cards[key] = card; grid.addWidget(card, index//3, index%3)
        layout.addLayout(grid)
        self.chart = HistoryChart("Live utilization", ("#4da3ff", "#9b7bff")); layout.addWidget(self.chart, 1)
    def update_data(self, d):
        c, m, g, disk, net, sys = (d[k] for k in ("cpu", "memory", "gpu", "disk", "network", "system"))
        self.cards["CPU"].update_metric(f"{c['percent']:.1f}%", f"{c['model']} · {c['logical']} logical cores", c["percent"])
        self.cards["Memory"].update_metric(f"{m['percent']:.1f}%", f"{bytes_human(m['used'])} used of {bytes_human(m['total'])}", m["percent"])
        if g.get("available"):
            self.cards["GPU"].update_metric(f"{g['utilization']}%", f"{g['name']} · {bytes_human(g['memory_used'])}/{bytes_human(g['memory_total'])} VRAM", g["utilization"])
        else: self.cards["GPU"].update_metric("Unavailable", g.get("reason", "No supported GPU detected."))
        drive = disk["drives"][0] if disk["drives"] else None
        self.cards["Disk"].update_metric(f"{drive['percent']:.1f}% used" if drive else "Unavailable",
            f"{bytes_human(disk['read_bps'])} read/s · {bytes_human(disk['write_bps'])} write/s" if drive else "No accessible drives",
            drive["percent"] if drive else None)
        active = net.get("active")
        self.cards["Network"].update_metric(f"↓ {speed_human(active['download_bps'])}" if active else "Disconnected",
            f"↑ {speed_human(active['upload_bps'])} · {active['name']}" if active else "No active interface")
        self.cards["System"].update_metric(sys["hostname"], f"{sys['windows']} · uptime {duration_human(sys['uptime'])}")
        self.chart.push(c["percent"], m["percent"])
