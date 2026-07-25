"""
QR code helper.
Uses the `qrcode` package if installed (see requirements.txt).
If it's not installed, falls back to embedding the bill link as plain
text on the PDF instead of a scannable code, so the app never crashes.
"""
import os

try:
    import qrcode
    QRCODE_AVAILABLE = True
except ImportError:
    QRCODE_AVAILABLE = False


def generate_qr(data: str, save_path: str) -> bool:
    """Generate a QR code PNG at save_path. Returns True on success."""
    if not QRCODE_AVAILABLE:
        return False
    try:
        img = qrcode.make(data, box_size=6, border=2)
        img.save(save_path)
        return True
    except Exception:
        return False
