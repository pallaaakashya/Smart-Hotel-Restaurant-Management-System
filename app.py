import os
from flask import Flask, session, redirect, url_for, request
from utils.db import init_db

from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.restaurant_settings import settings_bp
from routes.rooms import rooms_bp
from routes.customers import customers_bp
from routes.menu import menu_bp
from routes.orders import orders_bp
from routes.billing import billing_bp
from routes.reports import reports_bp
from routes.employees import employees_bp
from routes.inventory import inventory_bp
from routes.backup import backup_bp


def create_app():
    app = Flask(__name__)
    app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-in-production")
    app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # 8MB uploads

    init_db()

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(rooms_bp)
    app.register_blueprint(customers_bp)
    app.register_blueprint(menu_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(billing_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(employees_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(backup_bp)

    # ---- simple auth guard for every page except login/static ----
    @app.before_request
    def require_login():
        open_endpoints = {"auth.login", "static"}
        if request.endpoint is None:
            return
        if request.endpoint in open_endpoints:
            return
        if not session.get("user_id"):
            return redirect(url_for("auth.login"))

    @app.context_processor
    def inject_globals():
        from utils.db import query
        settings = query("SELECT * FROM restaurant_settings WHERE id=1", one=True)
        return dict(
            g_settings=settings,
            g_user=session.get("username"),
            g_role=session.get("role"),
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
