"""Generate the bundled 64x64 application icon as a PNG-backed ICO."""
import struct
from pathlib import Path
from PySide6.QtCore import QBuffer, QIODevice, Qt
from PySide6.QtGui import QColor, QFont, QImage, QPainter
from PySide6.QtWidgets import QApplication

target = Path(__file__).resolve().parents[1] / "app" / "assets" / "icons" / "app.ico"
target.parent.mkdir(parents=True, exist_ok=True)
application = QApplication.instance() or QApplication([])
image = QImage(64, 64, QImage.Format.Format_ARGB32)
image.fill(Qt.GlobalColor.transparent)
painter = QPainter(image)
painter.setRenderHint(QPainter.RenderHint.Antialiasing)
painter.setBrush(QColor("#4da3ff"))
painter.setPen(Qt.PenStyle.NoPen)
painter.drawRoundedRect(3, 3, 58, 58, 15, 15)
painter.setPen(QColor("white"))
painter.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
painter.drawText(image.rect(), Qt.AlignmentFlag.AlignCenter, "PR")
painter.end()
buffer = QBuffer()
buffer.open(QIODevice.OpenModeFlag.WriteOnly)
image.save(buffer, "PNG")
png = bytes(buffer.data())
target.write_bytes(struct.pack("<HHH", 0, 1, 1) + struct.pack("<BBBBHHII", 64, 64, 0, 0, 1, 32, len(png), 22) + png)
print(f"Created {target} ({target.stat().st_size} bytes)")
