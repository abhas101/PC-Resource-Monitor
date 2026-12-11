"""Application defaults and paths."""
from pathlib import Path
from PySide6.QtCore import QStandardPaths

APP_NAME = "PC Resource Monitor"
APP_VERSION = "1.0.0"
DEFAULT_REFRESH_MS = 1000
MIN_REFRESH_MS = 500
MAX_REFRESH_MS = 10000
HISTORY_POINTS = 120

def data_dir() -> Path:
    path = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation))
    path.mkdir(parents=True, exist_ok=True)
    return path
