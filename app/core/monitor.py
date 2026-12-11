"""Single polling worker; UI receives immutable snapshots via Qt signals."""
import time
import psutil
from PySide6.QtCore import QThread, Signal
from . import cpu, memory, gpu, disk, processes, system_info
from .network import NetworkSampler

class MonitorWorker(QThread):
    snapshot = Signal(dict)
    failed = Signal(str)
    def __init__(self, interval_ms=1000):
        super().__init__(); self.interval_ms = interval_ms; self._paused = False; self._stopping = False
        self._network = NetworkSampler(); self._previous_disk = psutil.disk_io_counters()
        self._previous_time = time.monotonic()
    def set_interval(self, value): self.interval_ms = max(500, min(10000, int(value)))
    def set_paused(self, value): self._paused = bool(value)
    def stop(self): self._stopping = True; self.wait(3000)
    def run(self):
        while not self._stopping:
            started = time.monotonic()
            if not self._paused:
                try:
                    elapsed = max(0.001, started-self._previous_time)
                    io = disk.collect(self._previous_disk, elapsed)
                    self._previous_disk = io.pop("io", None)
                    payload = {"timestamp": time.time(), "cpu": cpu.collect(), "memory": memory.collect(),
                               "gpu": gpu.collect(), "disk": io, "network": self._network.collect(elapsed),
                               "processes": processes.collect(), "system": system_info.collect()}
                    self.snapshot.emit(payload)
                except Exception as exc:
                    self.failed.emit(str(exc))
            self._previous_time = started
            self.msleep(max(50, self.interval_ms-int((time.monotonic()-started)*1000)))
