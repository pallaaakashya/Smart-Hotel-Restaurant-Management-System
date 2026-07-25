import os
from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from utils.db import query, execute

rooms_bp = Blueprint("rooms", __name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOM_IMG_DIR = os.path.join(BASE_DIR, "static", "uploads", "rooms")


@rooms_bp.route("/rooms")
def rooms_list():
    rooms = query("SELECT * FROM rooms ORDER BY room_number")
    prices = query("SELECT * FROM room_prices ORDER BY room_type")
    return render_template("rooms.html", rooms=rooms, prices=prices)


@rooms_bp.route("/rooms/add", methods=["GET", "POST"])
def room_add():
    if request.method == "POST":
        image_path = None
        file = request.files.get("image")
        if file and file.filename:
            os.makedirs(ROOM_IMG_DIR, exist_ok=True)
            filename = secure_filename(file.filename)
            file.save(os.path.join(ROOM_IMG_DIR, filename))
            image_path = f"uploads/rooms/{filename}"

        execute(
            """INSERT INTO rooms (room_number, room_type, price, status, floor, description, image_path)
               VALUES (?,?,?,?,?,?,?)""",
            (
                request.form["room_number"],
                request.form["room_type"],
                float(request.form.get("price") or 0),
                request.form.get("status", "available"),
                request.form.get("floor"),
                request.form.get("description"),
                image_path,
            ),
        )
        flash("Room added.", "success")
        return redirect(url_for("rooms.rooms_list"))

    prices = query("SELECT * FROM room_prices ORDER BY room_type")
    return render_template("room_form.html", room=None, prices=prices)


@rooms_bp.route("/rooms/<int:room_id>/edit", methods=["GET", "POST"])
def room_edit(room_id):
    room = query("SELECT * FROM rooms WHERE id=?", (room_id,), one=True)
    if not room:
        flash("Room not found.", "error")
        return redirect(url_for("rooms.rooms_list"))

    if request.method == "POST":
        image_path = room["image_path"]
        file = request.files.get("image")
        if file and file.filename:
            os.makedirs(ROOM_IMG_DIR, exist_ok=True)
            filename = secure_filename(file.filename)
            file.save(os.path.join(ROOM_IMG_DIR, filename))
            image_path = f"uploads/rooms/{filename}"

        execute(
            """UPDATE rooms SET room_number=?, room_type=?, price=?, status=?,
               floor=?, description=?, image_path=? WHERE id=?""",
            (
                request.form["room_number"],
                request.form["room_type"],
                float(request.form.get("price") or 0),
                request.form.get("status", "available"),
                request.form.get("floor"),
                request.form.get("description"),
                image_path,
                room_id,
            ),
        )
        flash("Room updated.", "success")
        return redirect(url_for("rooms.rooms_list"))

    prices = query("SELECT * FROM room_prices ORDER BY room_type")
    return render_template("room_form.html", room=room, prices=prices)


@rooms_bp.route("/rooms/<int:room_id>/delete", methods=["POST"])
def room_delete(room_id):
    execute("DELETE FROM rooms WHERE id=?", (room_id,))
    flash("Room deleted.", "success")
    return redirect(url_for("rooms.rooms_list"))


@rooms_bp.route("/rooms/<int:room_id>/status/<string:new_status>", methods=["POST"])
def room_status(room_id, new_status):
    if new_status not in ("available", "occupied", "cleaning", "reserved"):
        flash("Invalid status.", "error")
    else:
        execute("UPDATE rooms SET status=? WHERE id=?", (new_status, room_id))
    return redirect(url_for("rooms.rooms_list"))


# ---- Dynamic pricing (module 4) ----
@rooms_bp.route("/rooms/pricing", methods=["POST"])
def update_pricing():
    room_type = request.form["room_type"]
    price = float(request.form["price"])
    existing = query("SELECT * FROM room_prices WHERE room_type=?", (room_type,), one=True)
    if existing:
        execute("UPDATE room_prices SET price=? WHERE room_type=?", (price, room_type))
    else:
        execute("INSERT INTO room_prices (room_type, price) VALUES (?,?)", (room_type, price))
    flash(f"Price for {room_type} updated to Rs.{price:.2f} (no coding needed!).", "success")
    return redirect(url_for("rooms.rooms_list"))


@rooms_bp.route("/rooms/pricing/add", methods=["POST"])
def add_pricing_type():
    room_type = request.form["room_type"].strip()
    price = float(request.form.get("price") or 0)
    if room_type:
        execute(
            "INSERT OR REPLACE INTO room_prices (room_type, price) VALUES (?,?)",
            (room_type, price),
        )
        flash(f"Room type '{room_type}' added.", "success")
    return redirect(url_for("rooms.rooms_list"))
