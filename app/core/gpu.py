"""Optional NVIDIA telemetry via NVML; no fabricated fallback readings."""
def collect() -> dict:
    try:
        import pynvml
        pynvml.nvmlInit()
        try:
            count = pynvml.nvmlDeviceGetCount()
            if count < 1:
                return {"available": False, "reason": "No NVIDIA GPU detected."}
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            memory = pynvml.nvmlDeviceGetMemoryInfo(handle)
            utilization = pynvml.nvmlDeviceGetUtilizationRates(handle)
            def optional(fn):
                try: return fn()
                except Exception: return None
            power = optional(lambda: pynvml.nvmlDeviceGetPowerUsage(handle) / 1000)
            clock = optional(lambda: pynvml.nvmlDeviceGetClockInfo(handle, pynvml.NVML_CLOCK_GRAPHICS))
            return {"available": True, "name": pynvml.nvmlDeviceGetName(handle),
                    "utilization": utilization.gpu, "memory_used": memory.used,
                    "memory_total": memory.total,
                    "temperature_c": optional(lambda: pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)),
                    "power_w": power, "clock_mhz": clock}
        finally:
            pynvml.nvmlShutdown()
    except Exception as exc:
        return {"available": False, "reason": f"NVIDIA monitoring unavailable: {exc}"}
