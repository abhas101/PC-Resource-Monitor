from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QGridLayout, QTableWidget, QTableWidgetItem, QLineEdit, QPushButton, QMessageBox, QHBoxLayout
from ..widgets import MetricCard
from ..charts import HistoryChart
from ...utils.formatting import bytes_human, speed_human
from PySide6.QtCore import Qt

class ProcessItem(QTableWidgetItem):
    def __lt__(self, other):
        left=self.data(Qt.ItemDataRole.UserRole); right=other.data(Qt.ItemDataRole.UserRole)
        if left is not None and right is not None: return left < right
        return self.text().casefold() < other.text().casefold()

class DetailPage(QWidget):
    def __init__(self, section):
        super().__init__(); self.section=section; self.cards={}; self.latest={}
        layout=QVBoxLayout(self); title=QLabel(section); title.setObjectName("heading"); layout.addWidget(title)
        self.grid=QGridLayout(); layout.addLayout(self.grid)
        self.chart=HistoryChart(f"{section} history", ("#4da3ff", "#9b7bff")); layout.addWidget(self.chart, 1)
        self.extra=QLabel(""); self.extra.setWordWrap(True); self.extra.setObjectName("muted"); layout.addWidget(self.extra)
        self.table=None; self.search=None
        if section=="Processes":
            row=QHBoxLayout(); self.search=QLineEdit(); self.search.setPlaceholderText("Search processes…"); self.search.textChanged.connect(self._filter); row.addWidget(self.search)
            self.kill=QPushButton("End process…"); self.kill.clicked.connect(self._terminate_selected); row.addWidget(self.kill); layout.addLayout(row)
            self.table=QTableWidget(0,4); self.table.setHorizontalHeaderLabels(["Name","PID","CPU %","Memory"]); self.table.setSortingEnabled(True); self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows); layout.addWidget(self.table,2)
    def _card(self,name):
        if name not in self.cards:
            card=MetricCard(name); self.cards[name]=card; i=len(self.cards)-1; self.grid.addWidget(card,i//3,i%3)
        return self.cards[name]
    def update_data(self,d):
        self.latest=d; s=self.section
        if s=="CPU":
            c=d['cpu']; self._card('Utilization').update_metric(f"{c['percent']:.1f}%", f"{c['logical']} logical · {c['physical']} physical cores",c['percent']); self._card('Frequency').update_metric(f"{c['frequency_mhz']:.0f} MHz" if c['frequency_mhz'] else "Unavailable", c['model']); self._card('Temperature').update_metric(f"{c['temperature_c']:.1f} °C" if c['temperature_c'] is not None else "Unavailable", "Sensor reading when supported"); self.chart.push(c['percent'])
            self.extra.setText("Per-core usage: " + " · ".join(f"Core {i+1}: {x:.0f}%" for i,x in enumerate(c['per_core'])))
        elif s=="Memory":
            m=d['memory']; self._card('Used RAM').update_metric(bytes_human(m['used']),f"of {bytes_human(m['total'])}",m['percent']); self._card('Available').update_metric(bytes_human(m['available'])); self._card('Page file').update_metric(f"{m['swap_percent']:.1f}%",f"{bytes_human(m['swap_used'])} / {bytes_human(m['swap_total'])}",m['swap_percent']); self.chart.push(m['percent'])
        elif s=="GPU":
            g=d['gpu']
            if g.get('available'):
                for n,v,detail,p in [('GPU usage',f"{g['utilization']}%",g['name'],g['utilization']),('VRAM',bytes_human(g['memory_used']),f"of {bytes_human(g['memory_total'])}",100*g['memory_used']/max(1,g['memory_total'])),('Temperature',f"{g['temperature_c']} °C" if g['temperature_c'] is not None else 'Unavailable','NVIDIA sensor',None),('Power',f"{g['power_w']} W" if g['power_w'] is not None else 'Unavailable',f"Clock {g['clock_mhz']} MHz" if g['clock_mhz'] else 'Power/clock when supported',None)]: self._card(n).update_metric(v,detail,p)
                self.chart.push(g['utilization'])
            else: self.extra.setText(g.get('reason','NVIDIA GPU monitoring is unavailable. Install a supported NVIDIA driver and pynvml.'))
        elif s=="Disk":
            di=d['disk']; self._card('Read speed').update_metric(speed_human(di['read_bps'])); self._card('Write speed').update_metric(speed_human(di['write_bps']))
            for idx,drive in enumerate(di['drives']): self._card(f"Drive {idx+1} · {drive['mountpoint']}").update_metric(f"{drive['percent']:.1f}% used",f"{bytes_human(drive['free'])} free of {bytes_human(drive['total'])}",drive['percent'])
            self.chart.push(0)
        elif s=="Network":
            n=d['network']; a=n.get('active')
            self._card('Download').update_metric(speed_human(a['download_bps']) if a else 'Unavailable',f"Total {bytes_human(n['total_received'])}")
            self._card('Upload').update_metric(speed_human(a['upload_bps']) if a else 'Unavailable',f"Total {bytes_human(n['total_sent'])}")
            self._card('Interface').update_metric(a['name'] if a else 'Disconnected','Active interface' if a else 'No connected interface')
            self.chart.push(min(100,a['download_bps']/1e6*100) if a else 0,min(100,a['upload_bps']/1e6*100) if a else 0)
            self.extra.setText("All interfaces: " + (" · ".join(x['name']+(' (up)' if x['is_up'] else ' (down)') for x in n['interfaces']) or 'None detected'))
        elif s=="Processes": self._update_processes(d['processes'])
        elif s=="System":
            info=d['system']
            for n,v in [('Windows',info['windows']),('Hostname',info['hostname']),('Processor',info['processor']),('Installed RAM',bytes_human(info['ram_total'])),('Uptime',f"{info['uptime']/3600:.1f} hours")]: self._card(n).update_metric(v)
    def _update_processes(self,rows):
        if not self.table:return
        self.table.setSortingEnabled(False); self.table.setRowCount(len(rows))
        for i,p in enumerate(rows):
            for j,val in enumerate((p['name'],str(p['pid']),f"{p['cpu']:.1f}",bytes_human(p['memory']))):
                item=ProcessItem(val); item.setData(Qt.ItemDataRole.UserRole, (p['name'].casefold(),p['pid'],p['cpu'],p['memory'])[j]); self.table.setItem(i,j,item)
        self.table.setSortingEnabled(True); self._filter(self.search.text())
    def _filter(self,text):
        if self.table:
            for i in range(self.table.rowCount()): self.table.setRowHidden(i, bool(text) and text.casefold() not in self.table.item(i,0).text().casefold())
    def _terminate_selected(self):
        row=self.table.currentRow()
        if row<0:return
        pid=int(self.table.item(row,1).text()); name=self.table.item(row,0).text()
        if QMessageBox.question(self,"End process",f"Terminate {name} (PID {pid})? Unsaved work in that process may be lost.")!=QMessageBox.StandardButton.Yes:return
        try:
            import psutil; psutil.Process(pid).terminate()
        except (psutil.NoSuchProcess, psutil.AccessDenied, OSError) as exc: QMessageBox.warning(self,"Could not end process",str(exc))
