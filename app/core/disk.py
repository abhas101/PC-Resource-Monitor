import psutil

def collect(previous=None, elapsed=1.0) -> dict:
    previous = previous or psutil.disk_io_counters()
    current = psutil.disk_io_counters()
    drives = []
    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
            drives.append({"device": part.device, "mountpoint": part.mountpoint, "fstype": part.fstype,
                           "total": usage.total, "used": usage.used, "free": usage.free,
                           "percent": usage.percent})
        except (PermissionError, OSError):
            continue
    scale = max(elapsed, 0.001)
    return {"drives": drives,
            "read_bps": max(0, current.read_bytes - previous.read_bytes) / scale if current and previous else 0,
            "write_bps": max(0, current.write_bytes - previous.write_bytes) / scale if current and previous else 0,
            "io": current}
