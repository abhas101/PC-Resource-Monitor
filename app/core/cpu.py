import platform
import psutil

def collect() -> dict:
    freq = psutil.cpu_freq()
    return {
        "percent": psutil.cpu_percent(interval=None),
        "per_core": psutil.cpu_percent(interval=None, percpu=True),
        "logical": psutil.cpu_count(logical=True) or 0,
        "physical": psutil.cpu_count(logical=False) or 0,
        "frequency_mhz": freq.current if freq else None,
        "max_frequency_mhz": freq.max if freq else None,
        "model": platform.processor() or platform.uname().processor or "Unknown processor",
        "temperature_c": _temperature(),
    }

def _temperature():
    try:
        temps = psutil.sensors_temperatures()
        candidates = [entry.current for rows in temps.values() for entry in rows if entry.current is not None]
        return max(candidates) if candidates else None
    except (AttributeError, OSError):
        return None
