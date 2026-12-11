"""Small bounded SQLite history store; failure is non-fatal."""
import sqlite3
from pathlib import Path

class HistoryStore:
    def __init__(self, path: Path, retention_days=7):
        self.path = path; self.retention_days = retention_days
        try:
            with sqlite3.connect(self.path) as db:
                db.execute("CREATE TABLE IF NOT EXISTS samples (at REAL, cpu REAL, memory REAL, network_down REAL, network_up REAL)")
        except sqlite3.Error: self.path = None
    def add(self, sample):
        if not self.path: return
        try:
            with sqlite3.connect(self.path) as db:
                db.execute("INSERT INTO samples VALUES (?, ?, ?, ?, ?)",
                           (sample["timestamp"], sample["cpu"]["percent"], sample["memory"]["percent"],
                            (sample["network"].get("active") or {}).get("download_bps", 0),
                            (sample["network"].get("active") or {}).get("upload_bps", 0)))
                db.execute("DELETE FROM samples WHERE at < strftime('%s','now', ?)", (f"-{self.retention_days} days",))
        except sqlite3.Error: self.path = None
