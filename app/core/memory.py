import psutil

def collect() -> dict:
    vm = psutil.virtual_memory()
    swap = psutil.swap_memory()
    return {"total": vm.total, "used": vm.used, "available": vm.available, "percent": vm.percent,
            "swap_total": swap.total, "swap_used": swap.used, "swap_percent": swap.percent}
