import psutil

class NetworkSampler:
    def __init__(self): self.previous = psutil.net_io_counters(pernic=True)
    def collect(self, elapsed=1.0):
        current = psutil.net_io_counters(pernic=True)
        link_states = psutil.net_if_stats()
        scale = max(elapsed, 0.001)
        interfaces = []
        for name, stats in current.items():
            old = self.previous.get(name, stats)
            interfaces.append({"name": name, "received": stats.bytes_recv, "sent": stats.bytes_sent,
                               "download_bps": max(0, stats.bytes_recv-old.bytes_recv)/scale,
                               "upload_bps": max(0, stats.bytes_sent-old.bytes_sent)/scale,
                               "is_up": bool(link_states.get(name) and link_states[name].isup)})
        self.previous = current
        active = next((item for item in interfaces if item["is_up"]), None)
        totals = psutil.net_io_counters()
        return {"interfaces": interfaces, "active": active,
                "total_received": totals.bytes_recv if totals else 0,
                "total_sent": totals.bytes_sent if totals else 0}
