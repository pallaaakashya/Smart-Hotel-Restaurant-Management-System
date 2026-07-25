import os
import base64
import cv2
import numpy as np
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from utils.db import query, execute
from utils.face_utils import enroll_face, recognize_face

customers_bp = Blueprint("customers", __name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUSTOMER_IMG_DIR = os.path.join(BASE_DIR, "static", "uploads", "customers")


def _decode_data_url(data_url):
    """Convert a 'data:image/jpeg;base64,...' string from the webcam capture
    into an OpenCV BGR image."""
    header, encoded = data_url.split(",", 1)
    binary = base64.b64decode(encoded)
    arr = np.frombuffer(binary, dtype=np.uint8)
    return cv2.imdecode(arr, cv2.IMREAD_COLOR)


@customers_bp.route("/customers")
def customers_list():
    customers = query(
        """SELECT c.*, r.room_number FROM customers c
           LEFT JOIN rooms r ON c.room_id = r.id
           ORDER BY c.id DESC"""
    )
    return render_template("customers.html", customers=customers)


@customers_bp.route("/customers/checkin", methods=["GET", "POST"])
def customer_checkin():
    if request.method == "POST":
        image_path = None
        photo_data_url = request.form.get("photo_data")  # captured via webcam JS

        if photo_data_url:
            img = _decode_data_url(photo_data_url)
            os.makedirs(CUSTOMER_IMG_DIR, exist_ok=True)
            filename = f"cust_{request.form.get('phone', 'x')}_{np.random.randint(10000)}.jpg"
            filepath = os.path.join(CUSTOMER_IMG_DIR, filename)
            cv2.imwrite(filepath, img)
            image_path = f"uploads/customers/{filename}"

        room_id = request.form.get("room_id") or None

        new_id = execute(
            """INSERT INTO customers
               (name, phone, address, aadhar_number, gender, image_path,
                check_in, check_out, guests, purpose, vehicle_number, room_id, status)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,'checked_in')""",
            (
                request.form["name"],
                request.form.get("phone"),
                request.form.get("address"),
                request.form.get("aadhar_number"),
                request.form.get("gender"),
                image_path,
                request.form.get("check_in"),
                request.form.get("check_out"),
                int(request.form.get("guests") or 1),
                request.form.get("purpose"),
                request.form.get("vehicle_number"),
                room_id,
            ),
        )

        # enroll face for future auto-recognition
        if photo_data_url:
            img = _decode_data_url(photo_data_url)
            enroll_face(img, new_id)

        if room_id:
            execute("UPDATE rooms SET status='occupied' WHERE id=?", (room_id,))

        flash("Customer checked in successfully.", "success")
        return redirect(url_for("customers.customers_list"))

    available_rooms = query("SELECT * FROM rooms WHERE status='available' ORDER BY room_number")
    return render_template("customer_form.html", available_rooms=available_rooms)


@customers_bp.route("/customers/recognize", methods=["POST"])
def recognize():
    """AJAX endpoint used by the webcam capture page: send a frame,
    get back a matching existing customer if there's a known face."""
    data = request.get_json(silent=True) or {}
    photo_data_url = data.get("photo_data")
    if not photo_data_url:
        return jsonify({"match": False})

    img = _decode_data_url(photo_data_url)
    customer_id = recognize_face(img)
    if customer_id:
        customer = query("SELECT * FROM customers WHERE id=?", (customer_id,), one=True)
        if customer:
            return jsonify({
                "match": True,
                "customer": dict(customer),
            })
    return jsonify({"match": False})


@customers_bp.route("/customers/<int:customer_id>/checkout", methods=["POST"])
def customer_checkout(customer_id):
    customer = query("SELECT * FROM customers WHERE id=?", (customer_id,), one=True)
    if customer:
        execute("UPDATE customers SET status='checked_out' WHERE id=?", (customer_id,))
        if customer["room_id"]:
            execute("UPDATE rooms SET status='cleaning' WHERE id=?", (customer["room_id"],))
    flash("Customer checked out.", "success")
    return redirect(url_for("customers.customers_list"))
