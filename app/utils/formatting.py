"""Human-friendly formatting helpers."""
def bytes_human(value: float | int, suffix: str = "B") -> str:
    amount = max(0.0, float(value))
    for unit in ("", "K", "M", "G", "T", "P"):
        if amount < 1024 or unit == "P":
            return f"{amount:.1f} {unit}{suffix}"
        amount /= 1024

def speed_human(value: float | int) -> str:
    return f"{bytes_human(value)}/s"

def duration_human(seconds: float | int) -> str:
    total = max(0, int(seconds))
    days, remainder = divmod(total, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{days}d {hours:02}:{minutes:02}:{secs:02}" if days else f"{hours:02}:{minutes:02}:{secs:02}"

def percent(value: float | int | None) -> str:
    return "Unavailable" if value is None else f"{value:.1f}%"
