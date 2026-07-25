import os
from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from utils.db import query, execute

menu_bp = Blueprint("menu", __name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MENU_IMG_DIR = os.path.join(BASE_DIR, "static", "uploads", "menu")


@menu_bp.route("/menu")
def menu_list():
    items = query("SELECT * FROM menu_items ORDER BY category, name")
    return render_template("menu.html", items=items)


@menu_bp.route("/menu/add", methods=["POST"])
def menu_add():
    image_path = None
    file = request.files.get("image")
    if file and file.filename:
        os.makedirs(MENU_IMG_DIR, exist_ok=True)
        filename = secure_filename(file.filename)
        file.save(os.path.join(MENU_IMG_DIR, filename))
        image_path = f"uploads/menu/{filename}"

    execute(
        "INSERT INTO menu_items (name, category, price, image_path, available) VALUES (?,?,?,?,1)",
        (request.form["name"], request.form.get("category"), float(request.form["price"]), image_path),
    )
    flash("Menu item added.", "success")
    return redirect(url_for("menu.menu_list"))


@menu_bp.route("/menu/<int:item_id>/edit", methods=["POST"])
def menu_edit(item_id):
    execute(
        "UPDATE menu_items SET name=?, category=?, price=?, available=? WHERE id=?",
        (
            request.form["name"],
            request.form.get("category"),
            float(request.form["price"]),
            1 if request.form.get("available") else 0,
            item_id,
        ),
    )
    flash("Menu item updated.", "success")
    return redirect(url_for("menu.menu_list"))


@menu_bp.route("/menu/<int:item_id>/delete", methods=["POST"])
def menu_delete(item_id):
    execute("DELETE FROM menu_items WHERE id=?", (item_id,))
    flash("Menu item deleted.", "success")
    return redirect(url_for("menu.menu_list"))
