import os
import random
import string
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_from_directory
from utils.db import query, execute
from utils.pdf_utils import build_bill_pdf

billing_bp = Blueprint("billing", __name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BILLS_DIR = os.path.join(BASE_DIR, "static", "bills")


def _generate_bill_number():
    today = datetime.now().strftime("%Y%m%d")
    suffix = "".join(random.choices(string.digits, k=4))
    return f"BILL-{today}-{suffix}"


@billing_bp.route("/billing", methods=["GET", "POST"])
def billing_form():
    if request.method == "POST":
        customer_id = request.form.get("customer_id") or None
        room_id = request.form.get("room_id") or None

        room_charge = float(request.form.get("room_charge") or 0)
        food_charge = float(request.form.get("food_charge") or 0)
        extra_bed = float(request.form.get("extra_bed") or 0)
        laundry = float(request.form.get("laundry") or 0)
        service_charge = float(request.form.get("service_charge") or 0)
        parking = float(request.form.get("parking") or 0)
        gst_percent = float(request.form.get("gst_percent") or 0)
        discount = float(request.form.get("discount") or 0)
        advance_paid = float(request.form.get("advance_paid") or 0)

        subtotal = room_charge + food_charge + extra_bed + laundry + service_charge + parking
        gst_amount = subtotal * gst_percent / 100
        grand_total = subtotal + gst_amount - discount
        balance = grand_total - advance_paid

        bill_number = _generate_bill_number()

        bill_id = execute(
            """INSERT INTO bills
               (bill_number, customer_id, room_id, room_charge, food_charge, extra_bed,
                laundry, service_charge, parking, gst_percent, gst_amount, discount,
                total_before_tax, grand_total, advance_paid, balance)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                bill_number, customer_id, room_id, room_charge, food_charge, extra_bed,
                laundry, service_charge, parking, gst_percent, gst_amount, discount,
                subtotal, grand_total, advance_paid, balance,
            ),
        )

        bill = query("SELECT * FROM bills WHERE id=?", (bill_id,), one=True)
        customer = query("SELECT * FROM customers WHERE id=?", (customer_id,), one=True) if customer_id else None
        room = query("SELECT * FROM rooms WHERE id=?", (room_id,), one=True) if room_id else None
        settings = query("SELECT * FROM restaurant_settings WHERE id=1", one=True)

        bill_url = url_for("billing.view_bill", bill_id=bill_id, _external=True)
        pdf_rel_path = build_bill_pdf(dict(bill), dict(customer) if customer else None,
                                       dict(room) if room else None, dict(settings), bill_url)
        execute("UPDATE bills SET pdf_path=? WHERE id=?", (pdf_rel_path, bill_id))

        flash(f"Bill {bill_number} generated.", "success")
        return redirect(url_for("billing.view_bill", bill_id=bill_id))

    customers = query(
        "SELECT * FROM customers WHERE status='checked_in' ORDER BY name"
    )
    rooms = query("SELECT * FROM rooms ORDER BY room_number")
    pending_orders = query("SELECT * FROM orders WHERE status IN ('delivered','pending','cooking') ORDER BY id DESC")
    return render_template("billing.html", customers=customers, rooms=rooms, pending_orders=pending_orders)


@billing_bp.route("/billing/<int:bill_id>")
def view_bill(bill_id):
    bill = query("SELECT * FROM bills WHERE id=?", (bill_id,), one=True)
    if not bill:
        flash("Bill not found.", "error")
        return redirect(url_for("billing.bill_history"))
    customer = query("SELECT * FROM customers WHERE id=?", (bill["customer_id"],), one=True) if bill["customer_id"] else None
    room = query("SELECT * FROM rooms WHERE id=?", (bill["room_id"],), one=True) if bill["room_id"] else None
    return render_template("bill_view.html", bill=bill, customer=customer, room=room)


@billing_bp.route("/billing/<int:bill_id>/pdf")
def download_bill_pdf(bill_id):
    bill = query("SELECT * FROM bills WHERE id=?", (bill_id,), one=True)
    if not bill or not bill["pdf_path"]:
        flash("PDF not available.", "error")
        return redirect(url_for("billing.bill_history"))
    filename = os.path.basename(bill["pdf_path"])
    return send_from_directory(BILLS_DIR, filename, as_attachment=True)


@billing_bp.route("/bill-history")
def bill_history():
    date_filter = request.args.get("date", "")
    phone = request.args.get("phone", "")
    room_number = request.args.get("room_number", "")
    customer_name = request.args.get("customer_name", "")
    bill_number = request.args.get("bill_number", "")

    sql = """SELECT b.*, c.name AS customer_name, c.phone AS phone, r.room_number AS room_number
              FROM bills b
              LEFT JOIN customers c ON b.customer_id = c.id
              LEFT JOIN rooms r ON b.room_id = r.id
              WHERE 1=1"""
    args = []
    if date_filter:
        sql += " AND date(b.created_at) = ?"
        args.append(date_filter)
    if phone:
        sql += " AND c.phone LIKE ?"
        args.append(f"%{phone}%")
    if room_number:
        sql += " AND r.room_number LIKE ?"
        args.append(f"%{room_number}%")
    if customer_name:
        sql += " AND c.name LIKE ?"
        args.append(f"%{customer_name}%")
    if bill_number:
        sql += " AND b.bill_number LIKE ?"
        args.append(f"%{bill_number}%")
    sql += " ORDER BY b.id DESC"

    bills = query(sql, tuple(args))
    return render_template(
        "bill_history.html", bills=bills,
        filters=dict(date=date_filter, phone=phone, room_number=room_number,
                     customer_name=customer_name, bill_number=bill_number),
    )
