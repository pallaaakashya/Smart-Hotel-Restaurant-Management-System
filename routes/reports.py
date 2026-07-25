from flask import Blueprint, render_template, request
from utils.db import query

reports_bp = Blueprint("reports", __name__)

RANGE_SQL = {
    "daily": "date(created_at) >= date('now','-6 day')",
    "weekly": "date(created_at) >= date('now','-7 week')",
    "monthly": "date(created_at) >= date('now','-11 month')",
    "yearly": "date(created_at) >= date('now','-4 year')",
}

GROUP_SQL = {
    "daily": "date(created_at)",
    "weekly": "strftime('%Y-W%W', created_at)",
    "monthly": "strftime('%Y-%m', created_at)",
    "yearly": "strftime('%Y', created_at)",
}


@reports_bp.route("/reports")
def reports():
    period = request.args.get("period", "daily")
    if period not in RANGE_SQL:
        period = "daily"

    group_expr = GROUP_SQL[period]
    range_clause = RANGE_SQL[period]

    income_rows = query(
        f"""SELECT {group_expr} AS period, COALESCE(SUM(grand_total),0) AS total
            FROM bills
            WHERE {range_clause}
            GROUP BY period
            ORDER BY period"""
    )

    room_type_income = query(
        """SELECT r.room_type AS label, COALESCE(SUM(b.room_charge),0) AS total
           FROM bills b JOIN rooms r ON b.room_id = r.id
           GROUP BY r.room_type"""
    )

    food_vs_room = query(
        """SELECT COALESCE(SUM(room_charge),0) AS room_total,
                  COALESCE(SUM(food_charge),0) AS food_total
           FROM bills""",
        one=True,
    )

    top_menu_items = query(
        """SELECT mi.name, SUM(oi.quantity) AS qty
           FROM order_items oi JOIN menu_items mi ON oi.menu_item_id = mi.id
           GROUP BY mi.name ORDER BY qty DESC LIMIT 5"""
    )

    return render_template(
        "reports.html",
        period=period,
        income_rows=income_rows,
        room_type_income=room_type_income,
        food_vs_room=food_vs_room,
        top_menu_items=top_menu_items,
    )
