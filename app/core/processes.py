import psutil

def collect(limit=500):
    rows = []
    for proc in psutil.process_iter(["pid", "name", "memory_info", "cpu_percent"]):
        try:
            info = proc.info
            rows.append({"pid": info["pid"], "name": info.get("name") or "Unknown",
                         "cpu": info.get("cpu_percent") or 0.0,
                         "memory": info["memory_info"].rss if info.get("memory_info") else 0})
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    return sorted(rows, key=lambda p: p["cpu"], reverse=True)[:limit]

def terminate(pid: int):
    proc = psutil.Process(int(pid))
    proc.terminate()
    return proc
