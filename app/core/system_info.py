import platform
import socket
import time
import psutil

def collect():
    return {"windows": f"{platform.system()} {platform.release()} ({platform.version()})",
            "hostname": socket.gethostname(), "processor": platform.processor() or "Unknown",
            "ram_total": psutil.virtual_memory().total, "boot_time": psutil.boot_time(),
            "uptime": max(0, time.time() - psutil.boot_time())}
