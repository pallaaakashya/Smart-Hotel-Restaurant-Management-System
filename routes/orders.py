from flask import Blueprint, render_template, request, redirect, url_for, flash
from utils.db import query, execute

orders_bp = Blueprint("orders", __name__)


@orders_bp.route("/orders")
def orders_list():
    orders = query("SELECT * FROM orders ORDER BY id DESC")
    order_data = []
    for o in orders:
        items = query(
            """SELECT oi.*, mi.name FROM order_items oi
               JOIN menu_items mi ON oi.menu_item_id = mi.id
               WHERE oi.order_id=?""",
            (o["id"],),
        )
        total = sum(i["price"] * i["quantity"] for i in items)
        order_data.append({"order": o, "items": items, "total": total})
    menu_items = query("SELECT * FROM menu_items WHERE available=1 ORDER BY category, name")
    return render_template("orders.html", order_data=order_data, menu_items=menu_items)


@orders_bp.route("/orders/add", methods=["POST"])
def order_add():
    order_id = execute(
        "INSERT INTO orders (table_number, waiter, status) VALUES (?,?, 'pending')",
        (request.form.get("table_number"), request.form.get("waiter")),
    )

    item_ids = request.form.getlist("menu_item_id")
    quantities = request.form.getlist("quantity")
    for mid, qty in zip(item_ids, quantities):
        if not mid or not qty or int(qty) <= 0:
            continue
        item = query("SELECT * FROM menu_items WHERE id=?", (mid,), one=True)
        if item:
            execute(
                "INSERT INTO order_items (order_id, menu_item_id, quantity, price) VALUES (?,?,?,?)",
                (order_id, mid, int(qty), item["price"]),
            )
    flash("Order created.", "success")
    return redirect(url_for("orders.orders_list"))


@orders_bp.route("/orders/<int:order_id>/status/<string:new_status>", methods=["POST"])
def order_status(order_id, new_status):
    if new_status in ("pending", "cooking", "delivered", "paid"):
        execute("UPDATE orders SET status=? WHERE id=?", (new_status, order_id))
    return redirect(url_for("orders.orders_list"))
