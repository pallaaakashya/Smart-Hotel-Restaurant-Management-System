from flask import Blueprint, render_template, request, redirect, url_for, flash
from utils.db import query, execute

inventory_bp = Blueprint("inventory", __name__)


@inventory_bp.route("/inventory")
def inventory_list():
    items = query("SELECT * FROM inventory ORDER BY item_name")
    return render_template("inventory.html", items=items)


@inventory_bp.route("/inventory/add", methods=["POST"])
def inventory_add():
    execute(
        """INSERT INTO inventory (item_name, quantity, unit, low_stock_threshold)
           VALUES (?,?,?,?)
           ON CONFLICT(item_name) DO UPDATE SET
             quantity = quantity + excluded.quantity""",
        (
            request.form["item_name"].strip(),
            float(request.form.get("quantity") or 0),
            request.form.get("unit", "kg"),
            float(request.form.get("low_stock_threshold") or 5),
        ),
    )
    flash("Inventory updated.", "success")
    return redirect(url_for("inventory.inventory_list"))


@inventory_bp.route("/inventory/<int:item_id>/edit", methods=["POST"])
def inventory_edit(item_id):
    execute(
        "UPDATE inventory SET quantity=?, unit=?, low_stock_threshold=? WHERE id=?",
        (
            float(request.form["quantity"]),
            request.form.get("unit", "kg"),
            float(request.form.get("low_stock_threshold") or 5),
            item_id,
        ),
    )
    flash("Inventory item updated.", "success")
    return redirect(url_for("inventory.inventory_list"))


@inventory_bp.route("/inventory/<int:item_id>/delete", methods=["POST"])
def inventory_delete(item_id):
    execute("DELETE FROM inventory WHERE id=?", (item_id,))
    flash("Inventory item deleted.", "success")
    return redirect(url_for("inventory.inventory_list"))
