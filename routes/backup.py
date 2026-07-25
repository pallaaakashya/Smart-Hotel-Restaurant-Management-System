import os
import shutil
import zipfile
from datetime import datetime
from flask import Blueprint, render_template, send_file, flash, redirect, url_for

backup_bp = Blueprint("backup", __name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "hotel.db")
BILLS_DIR = os.path.join(BASE_DIR, "static", "bills")
UPLOADS_DIR = os.path.join(BASE_DIR, "static", "uploads")
BACKUP_DIR = os.path.join(BASE_DIR, "backups")


@backup_bp.route("/settings/backup")
def backup_page():
    backups = []
    if os.path.exists(BACKUP_DIR):
        backups = sorted(os.listdir(BACKUP_DIR), reverse=True)
    return render_template("backup.html", backups=backups)


@backup_bp.route("/settings/backup/create", methods=["POST"])
def create_backup():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_name = f"backup_{timestamp}.zip"
    zip_path = os.path.join(BACKUP_DIR, zip_name)

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        if os.path.exists(DB_PATH):
            zf.write(DB_PATH, arcname="hotel.db")
        for folder, arc_prefix in [(BILLS_DIR, "bills"), (UPLOADS_DIR, "uploads")]:
            if os.path.exists(folder):
                for root, _, files in os.walk(folder):
                    for f in files:
                        full = os.path.join(root, f)
                        rel = os.path.relpath(full, folder)
                        zf.write(full, arcname=os.path.join(arc_prefix, rel))

    flash(f"Backup created: {zip_name}", "success")
    return redirect(url_for("backup.backup_page"))


@backup_bp.route("/settings/backup/download/<string:filename>")
def download_backup(filename):
    return send_file(os.path.join(BACKUP_DIR, filename), as_attachment=True)
