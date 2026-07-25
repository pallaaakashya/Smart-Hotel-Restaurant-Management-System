import os
from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from utils.db import query, execute

settings_bp = Blueprint("settings", __name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO_DIR = os.path.join(BASE_DIR, "static", "uploads", "logo")


@settings_bp.route("/restaurant-settings", methods=["GET", "POST"])
def restaurant_settings():
    if request.method == "POST":
        logo_path = request.form.get("existing_logo", "")
        file = request.files.get("logo")
        if file and file.filename:
            os.makedirs(LOGO_DIR, exist_ok=True)
            filename = secure_filename(file.filename)
            file.save(os.path.join(LOGO_DIR, filename))
            logo_path = f"uploads/logo/{filename}"

        execute(
            """UPDATE restaurant_settings SET
               hotel_name=?, logo_path=?, address=?, gst_number=?, phone=?,
               email=?, footer_text=?, theme_color=?, bill_font=?
               WHERE id=1""",
            (
                request.form.get("hotel_name"),
                logo_path,
                request.form.get("address"),
                request.form.get("gst_number"),
                request.form.get("phone"),
                request.form.get("email"),
                request.form.get("footer_text"),
                request.form.get("theme_color"),
                request.form.get("bill_font"),
            ),
        )
        flash("Restaurant settings updated. All future bills will use these details.", "success")
        return redirect(url_for("settings.restaurant_settings"))

    settings = query("SELECT * FROM restaurant_settings WHERE id=1", one=True)
    return render_template("restaurant_settings.html", settings=settings)
