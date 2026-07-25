from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from utils.db import query, execute

employees_bp = Blueprint("employees", __name__)


@employees_bp.route("/employees")
def employees_list():
    employees = query("SELECT * FROM employees ORDER BY name")
    today = date.today().isoformat()
    today_attendance = {
        row["employee_id"]: row["status"]
        for row in query("SELECT * FROM attendance WHERE date=?", (today,))
    }
    return render_template("employees.html", employees=employees,
                            today_attendance=today_attendance, today=today)


@employees_bp.route("/employees/add", methods=["POST"])
def employee_add():
    execute(
        "INSERT INTO employees (name, role, phone, salary, joined_date) VALUES (?,?,?,?,?)",
        (
            request.form["name"],
            request.form.get("role"),
            request.form.get("phone"),
            float(request.form.get("salary") or 0),
            request.form.get("joined_date") or date.today().isoformat(),
        ),
    )
    flash("Employee added.", "success")
    return redirect(url_for("employees.employees_list"))


@employees_bp.route("/employees/<int:emp_id>/edit", methods=["POST"])
def employee_edit(emp_id):
    execute(
        "UPDATE employees SET name=?, role=?, phone=?, salary=? WHERE id=?",
        (
            request.form["name"],
            request.form.get("role"),
            request.form.get("phone"),
            float(request.form.get("salary") or 0),
            emp_id,
        ),
    )
    flash("Employee updated.", "success")
    return redirect(url_for("employees.employees_list"))


@employees_bp.route("/employees/<int:emp_id>/delete", methods=["POST"])
def employee_delete(emp_id):
    execute("DELETE FROM employees WHERE id=?", (emp_id,))
    flash("Employee removed.", "success")
    return redirect(url_for("employees.employees_list"))


@employees_bp.route("/employees/<int:emp_id>/attendance/<string:status>", methods=["POST"])
def mark_attendance(emp_id, status):
    if status not in ("present", "absent", "leave"):
        return redirect(url_for("employees.employees_list"))
    today = date.today().isoformat()
    execute(
        """INSERT INTO attendance (employee_id, date, status) VALUES (?,?,?)
           ON CONFLICT(employee_id, date) DO UPDATE SET status=excluded.status""",
        (emp_id, today, status),
    )
    return redirect(url_for("employees.employees_list"))
