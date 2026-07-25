from flask import Blueprint, render_template
from datetime import date
from utils.db import query

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@dashboard_bp.route("/dashboard")
def dashboard():
    total_rooms = query("SELECT COUNT(*) c FROM rooms", one=True)["c"]
    available = query("SELECT COUNT(*) c FROM rooms WHERE status='available'", one=True)["c"]
    occupied = query("SELECT COUNT(*) c FROM rooms WHERE status='occupied'", one=True)["c"]
    ac_rooms = query("SELECT COUNT(*) c FROM rooms WHERE room_type LIKE '%AC%' AND room_type NOT LIKE '%Non%'", one=True)["c"]
    non_ac_rooms = query("SELECT COUNT(*) c FROM rooms WHERE room_type LIKE '%Non AC%'", one=True)["c"]

    today = date.today().isoformat()
    today_income_row = query(
        "SELECT COALESCE(SUM(grand_total),0) s FROM bills WHERE date(created_at)=?",
        (today,), one=True
    )
    today_income = today_income_row["s"]

    restaurant_orders_today = query(
        "SELECT COUNT(*) c FROM orders WHERE date(created_at)=?", (today,), one=True
    )["c"]

    # last 7 days income for the line graph
    income_trend = query(
        """SELECT date(created_at) d, COALESCE(SUM(grand_total),0) total
           FROM bills
           WHERE date(created_at) >= date('now','-6 day')
           GROUP BY date(created_at)
           ORDER BY d"""
    )

    room_status_counts = query(
        "SELECT status, COUNT(*) c FROM rooms GROUP BY status"
    )

    recent_bills = query(
        "SELECT * FROM bills ORDER BY id DESC LIMIT 5"
    )

    low_stock = query(
        "SELECT * FROM inventory WHERE quantity <= low_stock_threshold"
    )

    return render_template(
        "dashboard.html",
        total_rooms=total_rooms,
        available=available,
        occupied=occupied,
        ac_rooms=ac_rooms,
        non_ac_rooms=non_ac_rooms,
        today_income=today_income,
        restaurant_orders_today=restaurant_orders_today,
        income_trend=income_trend,
        room_status_counts=room_status_counts,
        recent_bills=recent_bills,
        low_stock=low_stock,
    )
