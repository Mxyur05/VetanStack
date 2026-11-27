from werkzeug.security import generate_password_hash, check_password_hash
import shutil
import csv
import io
import os
import math
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, session
from dotenv import load_dotenv
import datetime
from functools import wraps

load_dotenv()

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0
_sk_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".secret_key")
if os.environ.get("SECRET_KEY"):
    app.secret_key = os.environ["SECRET_KEY"]
elif os.path.exists(_sk_path):
    with open(_sk_path, "rb") as _f:
        app.secret_key = _f.read()
else:
    app.secret_key = os.urandom(32)
    with open(_sk_path, "wb") as _f:
        _f.write(app.secret_key)

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "payroll.db")


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorated_function


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def close_db(conn, cursor):
    try:
        if cursor:
            cursor.close()
    except Exception:
        pass

    try:
        if conn:
            conn.close()
    except Exception:
        pass


# ---------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------

@app.route("/")
@login_required
def home():
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM employees")
        total_employees = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM employees WHERE status = 'Active'")
        active_employees = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM employees WHERE status = 'Inactive'")
        inactive_employees = cursor.fetchone()[0]

        return render_template(
            "dashboard.html",
            total_employees=total_employees,
            active_employees=active_employees,
            inactive_employees=inactive_employees
        )

    except sqlite3.Error as e:
        return f"Database error: {e}"

    finally:
        close_db(conn, cursor)


# ---------------------------------------------------------
# EMPLOYEE LIST + ADD + SEARCH
# ---------------------------------------------------------

@app.route("/employees", methods=["GET", "POST"])
def employees():
    if request.method == "POST":
        emp_id = request.form.get("emp_id", "").strip()
        name = request.form.get("name", "").strip()
        pay = request.form.get("pay", "").strip()
        emp_type = request.form.get("type", "").strip()

        if not emp_id:
            flash("Employee ID cannot be empty!", "error")
            return redirect(url_for("employees"))

        if len(emp_id) > 20:
            flash("Employee ID must be 20 characters or less!", "error")
            return redirect(url_for("employees"))

        if " " in emp_id:
            flash("Employee ID cannot contain spaces!", "error")
            return redirect(url_for("employees"))

        if not name:
            flash("Employee name cannot be empty!", "error")
            return redirect(url_for("employees"))

        if len(name) > 100:
            flash("Employee name must be 100 characters or less!", "error")
            return redirect(url_for("employees"))

        if not all(ch.isalpha() or ch in " .'-" for ch in name):
            flash("Invalid characters in employee name!", "error")
            return redirect(url_for("employees"))

        try:
            pay = float(pay)
            if not math.isfinite(pay) or pay <= 0:
                raise ValueError
        except ValueError:
            flash("Pay must be a valid number greater than 0!", "error")
            return redirect(url_for("employees"))

        if emp_type not in ["Full-Time", "Part-Time"]:
            flash("Please select a valid employee type!", "error")
            return redirect(url_for("employees"))

        conn = None
        cursor = None

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT emp_id FROM employees WHERE emp_id = ?", (emp_id,))
            if cursor.fetchone():
                flash("Employee ID already exists!", "error")
                return redirect(url_for("employees"))

            cursor.execute(
                """
                INSERT INTO employees (emp_id, name, pay, type, status)
                VALUES (?, ?, ?, ?, 'Active')
                """,
                (emp_id, name, pay, emp_type)
            )
            conn.commit()
            flash("Employee added successfully!", "success")

        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            flash("Database error while adding employee!", "error")
            print("Database Error:", e)

        finally:
            close_db(conn, cursor)

        return redirect(url_for("employees"))

    search = request.args.get("search", "").strip()
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        if search:
            cursor.execute(
                """
                SELECT emp_id, name, pay, type, status
                FROM employees
                WHERE emp_id LIKE ? OR name LIKE ?
                ORDER BY emp_id
                """,
                (f"%{search}%", f"%{search}%")
            )
        else:
            cursor.execute(
                """
                SELECT emp_id, name, pay, type, status
                FROM employees
                ORDER BY emp_id
                """
            )

        employee_data = cursor.fetchall()
        return render_template("employees.html", employees=employee_data, search=search)

    except sqlite3.Error as e:
        return f"Database error: {e}"

    finally:
        close_db(conn, cursor)


# ---------------------------------------------------------
# EDIT EMPLOYEE
# ---------------------------------------------------------

@app.route("/employees/edit/<emp_id>", methods=["GET", "POST"])
def edit_employee(emp_id):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT emp_id, name, pay, type, status FROM employees WHERE emp_id = ?",
            (emp_id,)
        )
        employee = cursor.fetchone()

        if not employee:
            flash("Employee not found!", "error")
            return redirect(url_for("employees"))

        if request.method == "POST":
            name = request.form.get("name", "").strip()
            pay = request.form.get("pay", "").strip()
            emp_type = request.form.get("type", "").strip()

            if not name:
                flash("Employee name cannot be empty!", "error")
                return redirect(url_for("edit_employee", emp_id=emp_id))

            if len(name) > 100:
                flash("Employee name is too long!", "error")
                return redirect(url_for("edit_employee", emp_id=emp_id))

            if not all(ch.isalpha() or ch in " .'-" for ch in name):
                flash("Invalid characters in employee name!", "error")
                return redirect(url_for("edit_employee", emp_id=emp_id))

            try:
                pay = float(pay)
                if not math.isfinite(pay) or pay <= 0:
                    raise ValueError
            except ValueError:
                flash("Pay must be greater than 0!", "error")
                return redirect(url_for("edit_employee", emp_id=emp_id))

            if emp_type not in ["Full-Time", "Part-Time"]:
                flash("Invalid employee type!", "error")
                return redirect(url_for("edit_employee", emp_id=emp_id))

            cursor.execute(
                """
                UPDATE employees
                SET name = ?, pay = ?, type = ?
                WHERE emp_id = ?
                """,
                (name, pay, emp_type, emp_id)
            )
            conn.commit()
            flash("Employee updated successfully!", "success")
            return redirect(url_for("employees"))

        return render_template("edit_employee.html", employee=employee)

    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return f"Database error: {e}"

    finally:
        close_db(conn, cursor)


# ---------------------------------------------------------
# DEACTIVATE / ACTIVATE EMPLOYEE
# ---------------------------------------------------------

@app.route("/employees/deactivate/<emp_id>", methods=["POST"])
def deactivate_employee(emp_id):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE employees SET status = 'Inactive' WHERE emp_id = ?", (emp_id,))
        conn.commit()
        flash("Employee deactivated successfully!", "success")
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        flash("Unable to deactivate employee!", "error")
        print("Database Error:", e)
    finally:
        close_db(conn, cursor)

    return redirect(url_for("employees"))


@app.route("/employees/activate/<emp_id>", methods=["POST"])
def activate_employee(emp_id):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE employees SET status = 'Active' WHERE emp_id = ?", (emp_id,))
        conn.commit()
        flash("Employee activated successfully!", "success")
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        flash("Unable to activate employee!", "error")
        print("Database Error:", e)
    finally:
        close_db(conn, cursor)

    return redirect(url_for("employees"))


# ---------------------------------------------------------
# EMPLOYEE FULL HISTORY
# ---------------------------------------------------------

@app.route("/employees/history/<emp_id>")
def employee_history(emp_id):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT emp_id, name, pay, type, status FROM employees WHERE emp_id = ?",
            (emp_id,)
        )
        employee = cursor.fetchone()

        if not employee:
            flash("Employee not found!", "error")
            return redirect(url_for("employees"))

        cursor.execute(
            """
            SELECT date, time, status, hours
            FROM attendance
            WHERE emp_id = ?
            ORDER BY date DESC
            """,
            (emp_id,)
        )
        attendance = cursor.fetchall()

        cursor.execute(
            """
            SELECT payroll_month, basic_pay, overtime_hours, overtime_pay, total_pay
            FROM payroll
            WHERE emp_id = ?
            ORDER BY payroll_month DESC
            """,
            (emp_id,)
        )
        payroll = cursor.fetchall()

        return render_template(
            "employee_history.html",
            employee=employee,
            attendance=attendance,
            payroll=payroll
        )

    except sqlite3.Error as e:
        return f"Database error: {e}"

    finally:
        close_db(conn, cursor)


# ---------------------------------------------------------
# ATTENDANCE
# ---------------------------------------------------------

@app.route("/attendance")
def attendance():
    selected_date = request.args.get("date", "").strip()

    if not selected_date:
        selected_date = datetime.date.today().isoformat()

    try:
        parsed_date = datetime.datetime.strptime(selected_date, "%Y-%m-%d").date()
        selected_date_str = parsed_date.isoformat()
    except ValueError:
        flash("Invalid date!", "error")
        return redirect(url_for("attendance"))

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, emp_id, name, date, time, status, hours
            FROM attendance
            WHERE date = ?
            ORDER BY emp_id
            """,
            (selected_date_str,)
        )
        records = cursor.fetchall()

        cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE date = ? AND status = 'Present'",
            (selected_date_str,)
        )
        present_count = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE date = ? AND status = 'Absent'",
            (selected_date_str,)
        )
        absent_count = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE date = ? AND status = 'Present' AND hours > 8",
            (selected_date_str,)
        )
        overtime_count = cursor.fetchone()[0]

        return render_template(
            "attendance.html",
            records=records,
            selected_date=selected_date_str,
            present_count=present_count,
            absent_count=absent_count,
            overtime_count=overtime_count
        )

    except sqlite3.Error as e:
        return f"Database error: {e}"

    finally:
        close_db(conn, cursor)


@app.route("/attendance/record", methods=["POST"])
def record_attendance():
    emp_id = request.form.get("emp_id", "").strip()
    status = request.form.get("status", "").strip()
    hours_input = request.form.get("hours", "").strip()

    if not emp_id:
        flash("Employee ID cannot be empty!", "error")
        return redirect(url_for("attendance"))

    if status not in ["Present", "Absent"]:
        flash("Invalid attendance status!", "error")
        return redirect(url_for("attendance"))

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT emp_id, name, status FROM employees WHERE emp_id = ?", (emp_id,))
        employee = cursor.fetchone()

        if not employee:
            flash("Employee not found!", "error")
            return redirect(url_for("attendance"))

        if employee[2] == "Inactive":
            flash("Inactive employees cannot have attendance recorded!", "error")
            return redirect(url_for("attendance"))

        today_str = datetime.date.today().isoformat()
        current_time_str = datetime.datetime.now().strftime("%H:%M:%S")

        cursor.execute(
            "SELECT id FROM attendance WHERE emp_id = ? AND date = ?",
            (emp_id, today_str)
        )
        if cursor.fetchone():
            flash("Attendance already recorded for this employee today!", "error")
            return redirect(url_for("attendance"))

        if status == "Present":
            try:
                hours = float(hours_input)
                if hours < 0 or hours > 24:
                    raise ValueError
            except ValueError:
                flash("Working hours must be between 0 and 24!", "error")
                return redirect(url_for("attendance"))
        else:
            hours = 0

        cursor.execute(
            """
            INSERT INTO attendance (emp_id, name, date, time, status, hours)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (employee[0], employee[1], today_str, current_time_str, status, hours)
        )
        conn.commit()
        flash(f"Attendance recorded for {employee[1]}!", "success")

    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        print("Database Error:", e)
        flash("Database error while recording attendance!", "error")

    finally:
        close_db(conn, cursor)

    return redirect(url_for("attendance"))


@app.route("/attendance/update/<int:record_id>", methods=["GET", "POST"])
def update_attendance(record_id):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id, emp_id, name, date, time, status, hours FROM attendance WHERE id = ?",
            (record_id,)
        )
        record = cursor.fetchone()

        if not record:
            flash("Attendance record not found!", "error")
            return redirect(url_for("attendance"))

        if request.method == "POST":
            status = request.form.get("status", "").strip()
            hours_input = request.form.get("hours", "").strip()

            if status not in ["Present", "Absent"]:
                flash("Invalid status!", "error")
                return redirect(url_for("update_attendance", record_id=record_id))

            if status == "Present":
                try:
                    hours = float(hours_input)
                    if hours < 0 or hours > 24:
                        raise ValueError
                except ValueError:
                    flash("Working hours must be between 0 and 24!", "error")
                    return redirect(url_for("update_attendance", record_id=record_id))
            else:
                hours = 0

            cursor.execute(
                "UPDATE attendance SET status = ?, hours = ? WHERE id = ?",
                (status, hours, record_id)
            )
            conn.commit()
            flash("Attendance updated successfully!", "success")
            return redirect(url_for("attendance"))

        return render_template("edit_attendance.html", record=record)

    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return f"Database error: {e}"

    finally:
        close_db(conn, cursor)


# ---------------------------------------------------------
# PAYROLL
# ---------------------------------------------------------

@app.route("/payroll")
def payroll():
    month = request.args.get("month", "").strip()

    if not month:
        month = datetime.date.today().strftime("%Y-%m")

    try:
        year, month_number = map(int, month.split("-"))
        start_date = datetime.date(year, month_number, 1).isoformat()
        if month_number == 12:
            end_date = datetime.date(year + 1, 1, 1).isoformat()
        else:
            end_date = datetime.date(year, month_number + 1, 1).isoformat()
    except ValueError:
        flash("Invalid month. Use YYYY-MM.", "error")
        return redirect(url_for("payroll"))

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT DISTINCT e.emp_id, e.name, e.pay, e.type
            FROM employees e
            JOIN attendance a ON e.emp_id = a.emp_id
            WHERE a.date >= ? AND a.date < ?
            ORDER BY e.emp_id
            """,
            (start_date, end_date)
        )
        employees_data = cursor.fetchall()

        payroll_data = []
        total_payroll = 0

        for employee in employees_data:
            emp_id, name, pay, emp_type = employee[0], employee[1], float(employee[2]), employee[3]

            cursor.execute(
                """
                SELECT status, hours
                FROM attendance
                WHERE emp_id = ? AND date >= ? AND date < ?
                """,
                (emp_id, start_date, end_date)
            )
            records = cursor.fetchall()

            total_hours = 0
            overtime_hours = 0
            present_days = 0
            absent_days = 0

            for record in records:
                status, hours = record[0], float(record[1])
                if status == "Present":
                    present_days += 1
                    total_hours += hours
                    if hours > 8:
                        overtime_hours += hours - 8
                elif status == "Absent":
                    absent_days += 1

            basic_pay = total_hours * pay if emp_type == "Part-Time" else pay
            overtime_pay = overtime_hours * 100
            total_pay = basic_pay + overtime_pay
            total_payroll += total_pay

            payroll_data.append({
                "emp_id": emp_id,
                "name": name,
                "type": emp_type,
                "present_days": present_days,
                "absent_days": absent_days,
                "total_hours": total_hours,
                "overtime_hours": overtime_hours,
                "basic_pay": basic_pay,
                "overtime_pay": overtime_pay,
                "total_pay": total_pay
            })

        return render_template(
            "payroll.html",
            month=month,
            payroll_data=payroll_data,
            total_payroll=total_payroll
        )

    except sqlite3.Error as e:
        return f"Database error: {e}"

    finally:
        close_db(conn, cursor)


@app.route("/payroll/save/<emp_id>/<month>", methods=["POST"])
def save_payroll(emp_id, month):
    try:
        year, month_number = map(int, month.split("-"))
        payroll_month = datetime.date(year, month_number, 1).isoformat()
    except ValueError:
        flash("Invalid payroll month!", "error")
        return redirect(url_for("payroll"))

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT pay, type FROM employees WHERE emp_id = ?", (emp_id,))
        employee = cursor.fetchone()

        if not employee:
            flash("Employee not found!", "error")
            return redirect(url_for("payroll", month=month))

        pay, emp_type = float(employee[0]), employee[1]
        start_date = payroll_month
        end_date = (
            datetime.date(year + 1, 1, 1).isoformat()
            if month_number == 12
            else datetime.date(year, month_number + 1, 1).isoformat()
        )

        cursor.execute(
            "SELECT status, hours FROM attendance WHERE emp_id = ? AND date >= ? AND date < ?",
            (emp_id, start_date, end_date)
        )
        records = cursor.fetchall()

        total_hours = 0
        overtime_hours = 0
        for record in records:
            if record[0] == "Present":
                hours = float(record[1])
                total_hours += hours
                if hours > 8:
                    overtime_hours += hours - 8

        basic_pay = total_hours * pay if emp_type == "Part-Time" else pay
        overtime_pay = overtime_hours * 100
        total_pay = basic_pay + overtime_pay

        cursor.execute(
            "SELECT id FROM payroll WHERE emp_id = ? AND payroll_month = ?",
            (emp_id, payroll_month)
        )
        if cursor.fetchone():
            cursor.execute(
                """
                UPDATE payroll
                SET basic_pay = ?, overtime_hours = ?, overtime_pay = ?, total_pay = ?
                WHERE emp_id = ? AND payroll_month = ?
                """,
                (basic_pay, overtime_hours, overtime_pay, total_pay, emp_id, payroll_month)
            )
        else:
            cursor.execute(
                """
                INSERT INTO payroll (emp_id, basic_pay, overtime_hours, overtime_pay, total_pay, payroll_month)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (emp_id, basic_pay, overtime_hours, overtime_pay, total_pay, payroll_month)
            )

        conn.commit()
        flash("Payroll saved successfully!", "success")

    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        flash("Database error while saving payroll!", "error")
        print("Database Error:", e)

    finally:
        close_db(conn, cursor)

    return redirect(url_for("payroll", month=month))




@app.route("/payslip/<emp_id>/<month>")
def payslip_page(emp_id, month):
    try:
        year, month_number = map(int, month.split("-"))
        start_date = datetime.date(year, month_number, 1).isoformat()
        end_date = (
            datetime.date(year + 1, 1, 1).isoformat()
            if month_number == 12
            else datetime.date(year, month_number + 1, 1).isoformat()
        )
    except ValueError:
        flash("Invalid payroll month!", "error")
        return redirect(url_for("payroll"))

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT emp_id, name, pay, type FROM employees WHERE emp_id = ?", (emp_id,))
        employee = cursor.fetchone()

        if not employee:
            flash("Employee not found!", "error")
            return redirect(url_for("payroll"))

        cursor.execute(
            """
            SELECT date, status, hours
            FROM attendance
            WHERE emp_id = ? AND date >= ? AND date < ?
            ORDER BY date
            """,
            (emp_id, start_date, end_date)
        )
        attendance = cursor.fetchall()

        total_hours = 0
        overtime_hours = 0
        present_days = 0
        absent_days = 0

        for record in attendance:
            status, hours = record[1], float(record[2])
            if status == "Present":
                present_days += 1
                total_hours += hours
                if hours > 8:
                    overtime_hours += hours - 8
            elif status == "Absent":
                absent_days += 1

        pay, emp_type = float(employee[2]), employee[3]
        basic_pay = total_hours * pay if emp_type == "Part-Time" else pay
        overtime_pay = overtime_hours * 100
        total_pay = basic_pay + overtime_pay

        return render_template(
            "payslip.html",
            employee=employee,
            month=month,
            present_days=present_days,
            absent_days=absent_days,
            total_hours=total_hours,
            overtime_hours=overtime_hours,
            basic_pay=basic_pay,
            overtime_pay=overtime_pay,
            total_pay=total_pay
        )

    except sqlite3.Error as e:
        return f"Database error: {e}"

    finally:
        close_db(conn, cursor)

# ---------------------------------------------------------


# ---------------------------------------------------------
# LOGIN / LOGOUT
# ---------------------------------------------------------



@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))















def _compute_performance_metrics(cursor, target_month=""):
    start_date = None
    end_date = None
    if target_month:
        year, month_number = map(int, target_month.split("-"))
        start_date = datetime.date(year, month_number, 1).isoformat()
        end_date = (
            datetime.date(year + 1, 1, 1).isoformat()
            if month_number == 12
            else datetime.date(year, month_number + 1, 1).isoformat()
        )

    cursor.execute("SELECT emp_id, name, type, status FROM employees ORDER BY emp_id")
    all_employees = cursor.fetchall()

    perf_list = []
    total_rate_sum = 0.0
    rated_count = 0
    total_ot_hours = 0.0

    for emp in all_employees:
        emp_id, name, emp_type, emp_status = emp
        if start_date and end_date:
            cursor.execute(
                "SELECT status, hours FROM attendance WHERE emp_id = ? AND date >= ? AND date < ?",
                (emp_id, start_date, end_date)
            )
        else:
            cursor.execute(
                "SELECT status, hours FROM attendance WHERE emp_id = ?",
                (emp_id,)
            )

        rows = cursor.fetchall()
        total_days = len(rows)
        present_days = sum(1 for r in rows if r[0] == "Present")
        absent_days = sum(1 for r in rows if r[0] == "Absent")
        total_hours = sum(float(r[1]) for r in rows if r[0] == "Present")
        overtime_hours = sum(max(0.0, float(r[1]) - 8.0) for r in rows if r[0] == "Present")

        attendance_rate = round((present_days / total_days) * 100, 1) if total_days > 0 else 0.0
        avg_daily_hours = round(total_hours / present_days, 1) if present_days > 0 else 0.0

        if total_days == 0:
            score = 0
            rating = "No Logs"
            badge_class = "orange"
        else:
            ot_bonus = min(20.0, overtime_hours * 1.5) if present_days > 0 else 0.0
            score = min(100, round(attendance_rate * 0.8 + ot_bonus))
            total_rate_sum += attendance_rate
            rated_count += 1
            total_ot_hours += overtime_hours

            if score >= 90:
                rating = "Excellent"
                badge_class = "active"
            elif score >= 75:
                rating = "Good"
                badge_class = "blue"
            elif score >= 50:
                rating = "Average"
                badge_class = "orange"
            else:
                rating = "Needs Review"
                badge_class = "inactive"

        reason = (
            "100% Attendance & High Overtime"
            if attendance_rate == 100.0 and overtime_hours > 0
            else ("Perfect Attendance Record" if attendance_rate == 100.0 else "Top Consistency & Shift Hours")
        )

        perf_list.append({
            "emp_id": emp_id,
            "name": name,
            "type": emp_type,
            "status": emp_status,
            "present_days": present_days,
            "absent_days": absent_days,
            "total_hours": total_hours,
            "overtime_hours": overtime_hours,
            "avg_daily_hours": avg_daily_hours,
            "attendance_rate": attendance_rate,
            "score": score,
            "rating": rating,
            "badge_class": badge_class,
            "reason": reason,
            "period_pay": 0.0
        })

    perf_list.sort(key=lambda x: (x["score"], x["total_hours"]), reverse=True)
    avg_attendance = round(total_rate_sum / rated_count, 1) if rated_count > 0 else 0.0
    eotm = perf_list[0] if perf_list and perf_list[0]["score"] > 0 else None
    return perf_list, avg_attendance, total_ot_hours, eotm


@app.route("/payroll_records")
@login_required
def payroll_records():
    month = request.args.get("month", "").strip()
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = {r[0] for r in cursor.fetchall()}
        rec_table = "payroll_records" if "payroll_records" in tables else ("payroll" if "payroll" in tables else None)

        records = []
        total_basic_pay = 0.0
        total_overtime_pay = 0.0
        grand_total_salary = 0.0
        total_hours_sum = 0.0
        total_ot_sum = 0.0

        if rec_table:
            cursor.execute(f"PRAGMA table_info({rec_table})")
            cols = [c[1] for c in cursor.fetchall()]

            if month and "month" in cols:
                cursor.execute(f"SELECT * FROM {rec_table} WHERE month = ? ORDER BY month DESC, emp_id ASC", (month,))
            else:
                order_col = "month DESC, emp_id ASC" if "month" in cols else "rowid DESC"
                cursor.execute(f"SELECT * FROM {rec_table} ORDER BY {order_col}")

            raw_rows = cursor.fetchall()
            cursor.execute("SELECT emp_id, name, type FROM employees")
            emp_map = {r[0]: (r[1], r[2]) for r in cursor.fetchall()}

            for row in raw_rows:
                row_dict = dict(zip(cols, row))
                eid = row_dict.get("emp_id", "")
                emp_name, emp_type = emp_map.get(eid, (row_dict.get("name", eid), row_dict.get("type", "Full-Time")))
                b_pay = float(row_dict.get("basic_pay", row_dict.get("basic_salary", 0.0)) or 0.0)
                o_pay = float(row_dict.get("overtime_pay", 0.0) or 0.0)
                t_pay = float(row_dict.get("total_pay", row_dict.get("net_salary", b_pay + o_pay)) or 0.0)
                t_hrs = float(row_dict.get("total_hours", 0.0) or 0.0)
                o_hrs = float(row_dict.get("overtime_hours", 0.0) or 0.0)

                total_basic_pay += b_pay
                total_overtime_pay += o_pay
                grand_total_salary += t_pay
                total_hours_sum += t_hrs
                total_ot_sum += o_hrs

                records.append({
                    "emp_id": eid,
                    "name": emp_name,
                    "type": emp_type,
                    "month": row_dict.get("month", month or "N/A"),
                    "present_days": int(row_dict.get("present_days", 0) or 0),
                    "absent_days": int(row_dict.get("absent_days", 0) or 0),
                    "total_hours": t_hrs,
                    "overtime_hours": o_hrs,
                    "basic_pay": b_pay,
                    "overtime_pay": o_pay,
                    "total_pay": t_pay
                })

        eotm_period = month
        if not eotm_period:
            cursor.execute("SELECT substr(MAX(date), 1, 7) FROM attendance")
            latest_att = cursor.fetchone()
            eotm_period = latest_att[0] if latest_att and latest_att[0] else ""

        ledger_performance, _, _, eotm = _compute_performance_metrics(cursor, eotm_period)

        if eotm:
            matching_pay = sum(r["total_pay"] for r in records if r["emp_id"] == eotm["emp_id"] and (not eotm_period or r["month"] == eotm_period))
            eotm["period_pay"] = matching_pay

        return render_template(
            "payroll_records.html",
            records=records,
            month=month,
            total_basic_pay=total_basic_pay,
            total_overtime_pay=total_overtime_pay,
            grand_total_salary=grand_total_salary,
            total_hours_sum=total_hours_sum,
            total_ot_sum=total_ot_sum,
            eotm=eotm,
            eotm_period=eotm_period or "All Time",
            ledger_performance=ledger_performance
        )
    except sqlite3.Error as e:
        return f"Database error: {e}"
    finally:
        close_db(conn, cursor)


@app.route("/performance")
@login_required
def performance():
    month = request.args.get("month", "").strip()
    if month:
        try:
            year, month_number = map(int, month.split("-"))
            datetime.date(year, month_number, 1)
        except ValueError:
            flash("Invalid month filter. Use YYYY-MM.", "error")
            return redirect(url_for("performance"))

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        eotm_period = month
        if not eotm_period:
            cursor.execute("SELECT substr(MAX(date), 1, 7) FROM attendance")
            latest_att = cursor.fetchone()
            eotm_period = latest_att[0] if latest_att and latest_att[0] else ""

        performance_data, avg_attendance, total_ot_hours, _ = _compute_performance_metrics(cursor, month)
        _, _, _, eotm = _compute_performance_metrics(cursor, eotm_period)
        top_performer = performance_data[0]["name"] if performance_data and performance_data[0]["score"] > 0 else "N/A"

        return render_template(
            "performance.html",
            month=month,
            performance_data=performance_data,
            avg_attendance=avg_attendance,
            top_performer=top_performer,
            total_ot_hours=total_ot_hours,
            eotm=eotm,
            eotm_period=eotm_period or "All Time"
        )
    except sqlite3.Error as e:
        return f"Database error: {e}"
    finally:
        close_db(conn, cursor)









@app.route("/export/payroll.csv")
@login_required
def export_payroll_csv():
    month = request.args.get("month", "").strip()
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = {r[0] for r in cursor.fetchall()}
        rec_table = "payroll_records" if "payroll_records" in tables else ("payroll" if "payroll" in tables else None)

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Employee ID", "Name", "Type", "Period", "Present Days", "Absent Days", "Total Hours", "Overtime Hours", "Basic Pay (INR)", "Overtime Pay (INR)", "Total Salary (INR)"])

        if rec_table:
            cursor.execute(f"PRAGMA table_info({rec_table})")
            cols = [c[1] for c in cursor.fetchall()]
            if month and "month" in cols:
                cursor.execute(f"SELECT * FROM {rec_table} WHERE month = ? ORDER BY month DESC, emp_id ASC", (month,))
            else:
                cursor.execute(f"SELECT * FROM {rec_table} ORDER BY rowid DESC")

            raw_rows = cursor.fetchall()
            cursor.execute("SELECT emp_id, name, type FROM employees")
            emp_map = {r[0]: (r[1], r[2]) for r in cursor.fetchall()}

            for row in raw_rows:
                rd = dict(zip(cols, row))
                eid = rd.get("emp_id", "")
                ename, etype = emp_map.get(eid, (rd.get("name", eid), rd.get("type", "Full-Time")))
                b_pay = float(rd.get("basic_pay", rd.get("basic_salary", 0.0)) or 0.0)
                o_pay = float(rd.get("overtime_pay", 0.0) or 0.0)
                t_pay = float(rd.get("total_pay", rd.get("net_salary", b_pay + o_pay)) or 0.0)
                writer.writerow([
                    eid, ename, etype, rd.get("month", month or "N/A"),
                    int(rd.get("present_days", 0) or 0),
                    int(rd.get("absent_days", 0) or 0),
                    f"{float(rd.get('total_hours', 0.0) or 0.0):.1f}",
                    f"{float(rd.get('overtime_hours', 0.0) or 0.0):.1f}",
                    f"{b_pay:.2f}", f"{o_pay:.2f}", f"{t_pay:.2f}"
                ])

        filename = f"payroll_ledger_{month or 'all'}.csv"
        resp = app.response_class(output.getvalue(), mimetype="text/csv")
        resp.headers["Content-Disposition"] = f"attachment; filename={filename}"
        return resp
    finally:
        close_db(conn, cursor)


@app.route("/export/performance.csv")
@login_required
def export_performance_csv():
    month = request.args.get("month", "").strip()
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        perf_list, _, _, _ = _compute_performance_metrics(cursor, month)

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Rank", "Employee ID", "Name", "Type", "Status", "Attendance Rate (%)", "Present Days", "Absent Days", "Total Hours", "Overtime Hours", "Score (/100)", "Rating"])
        for idx, p in enumerate(perf_list, start=1):
            writer.writerow([
                idx, p["emp_id"], p["name"], p["type"], p["status"],
                p["attendance_rate"], p["present_days"], p["absent_days"],
                f"{p['total_hours']:.1f}", f"{p['overtime_hours']:.1f}",
                p["score"], p["rating"]
            ])

        filename = f"employee_performance_{month or 'all'}.csv"
        resp = app.response_class(output.getvalue(), mimetype="text/csv")
        resp.headers["Content-Disposition"] = f"attachment; filename={filename}"
        return resp
    finally:
        close_db(conn, cursor)


@app.route("/health")
def health_check():
    return {"status": "ok", "service": "Payroll System"}, 200










def _get_hr_settings(cursor):
    _ensure_enterprise_tables(cursor)
    cursor.execute("SELECT key, value FROM hr_settings")
    raw = dict(cursor.fetchall())
    return {
        "standard_shift_hours": float(raw.get("standard_shift_hours", 8.0) or 8.0),
        "overtime_rate": float(raw.get("overtime_rate", 100.0) or 100.0),
        "pf_percent": float(raw.get("pf_percent", 0.0) or 0.0),
        "pt_amount": float(raw.get("pt_amount", 0.0) or 0.0),
        "tds_percent": float(raw.get("tds_percent", 0.0) or 0.0),
        "emp_default_pin": raw.get("emp_default_pin", "")
    }


def _log_audit(cursor, action, details=""):
    _ensure_enterprise_tables(cursor)
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    actor = session.get("username", "System")
    role = session.get("role", "Guest")
    cursor.execute(
        "INSERT INTO audit_logs (timestamp, actor, role, action, details) VALUES (?, ?, ?, ?, ?)",
        (ts, actor, role, action, details)
    )




@app.after_request
def add_no_cache_headers(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

    # Automatically record administrative POST actions in Audit Log
    if request.method == "POST" and "username" in session and request.endpoint not in {"login"}:
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            _log_audit(cursor, f"POST {request.path}", f"Endpoint: {request.endpoint}")
            conn.commit()
        except sqlite3.Error:
            pass
        finally:
            close_db(conn, cursor)

    return response




@app.route("/leaves", methods=["GET", "POST"])
@login_required
def leaves():
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        _ensure_enterprise_tables(cursor)

        if request.method == "POST":
            emp_id = session.get("emp_id") if session.get("role") == "Employee" else request.form.get("emp_id", "").strip()
            leave_type = request.form.get("leave_type", "Paid Time Off").strip()
            start_date = request.form.get("start_date", "").strip()
            end_date = request.form.get("end_date", "").strip() or start_date
            reason = request.form.get("reason", "").strip()
            status = "Approved" if (session.get("role") != "Employee" and emp_id == "ALL_HOLIDAY") else "Pending"
            created_at = datetime.date.today().isoformat()

            cursor.execute(
                "INSERT INTO leaves (emp_id, leave_type, start_date, end_date, reason, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (emp_id, leave_type, start_date, end_date, reason, status, created_at)
            )
            conn.commit()
            flash("Leave / holiday entry submitted.", "success")
            return redirect(url_for("employee_portal") if session.get("role") == "Employee" else url_for("leaves"))

        cursor.execute("SELECT emp_id, name FROM employees WHERE status = 'Active' ORDER BY emp_id")
        employees = cursor.fetchall()
        cursor.execute("SELECT * FROM leaves ORDER BY id DESC")
        leave_rows = cursor.fetchall()
        return render_template("leaves.html", employees=employees, leave_rows=leave_rows)
    finally:
        close_db(conn, cursor)


@app.route("/leaves/<int:leave_id>/<new_status>", methods=["POST"])
@login_required
def update_leave_status(leave_id, new_status):
    if new_status not in {"Approved", "Rejected"}:
        return redirect(url_for("leaves"))
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        _ensure_enterprise_tables(cursor)
        cursor.execute("UPDATE leaves SET status = ? WHERE id = ?", (new_status, leave_id))
        conn.commit()
        flash(f"Leave #{leave_id} marked as {new_status}.", "success")
        return redirect(url_for("leaves"))
    finally:
        close_db(conn, cursor)




@app.route("/audit-log")
@login_required
def audit_log():
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        _ensure_enterprise_tables(cursor)
        cursor.execute("SELECT * FROM audit_logs ORDER BY id DESC LIMIT 100")
        logs = cursor.fetchall()
        return render_template("audit_log.html", logs=logs)
    finally:
        close_db(conn, cursor)






@app.route("/settings", methods=["GET", "POST"])
@login_required
def hr_settings():
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        _migrate_plaintext_passwords(cursor)
        settings = _get_hr_settings(cursor)

        if request.method == "POST":
            for key in ["standard_shift_hours", "overtime_rate", "pf_percent", "pt_amount", "tds_percent", "emp_default_pin"]:
                val = request.form.get(key, "").strip()
                cursor.execute("INSERT OR REPLACE INTO hr_settings (key, value) VALUES (?, ?)", (key, val))
            conn.commit()
            flash("HR & Tax rules updated successfully.", "success")
            return redirect(url_for("hr_settings"))

        conn.commit()
        backup_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups")
        os.makedirs(backup_dir, exist_ok=True)
        backup_files = []
        for fn in sorted(os.listdir(backup_dir), reverse=True)[:8]:
            if fn.endswith(".db"):
                fp = os.path.join(backup_dir, fn)
                backup_files.append({"name": fn, "size_kb": round(os.path.getsize(fp) / 1024, 1)})

        return render_template("settings.html", settings=settings, backup_files=backup_files)
    finally:
        close_db(conn, cursor)


@app.route("/settings/backup", methods=["POST"])
@login_required
def create_db_backup():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, "payroll.db")
    backup_dir = os.path.join(base_dir, "backups")
    os.makedirs(backup_dir, exist_ok=True)
    if not os.path.exists(db_path):
        flash("Database file not found.", "error")
        return redirect(url_for("hr_settings"))
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    dest_name = f"payroll_backup_{ts}.db"
    shutil.copy2(db_path, os.path.join(backup_dir, dest_name))
    flash(f"Backup created: {dest_name}", "success")
    return redirect(url_for("hr_settings"))


@app.route("/settings/backup/<path:filename>")
@login_required
def download_db_backup(filename):
    from flask import send_from_directory
    backup_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups")
    return send_from_directory(backup_dir, filename, as_attachment=True)


















@app.route("/portal-preview/<emp_id>")
@login_required
def preview_employee_portal(emp_id):
    session["role"] = "Employee"
    session["emp_id"] = emp_id
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM employees WHERE emp_id = ?", (emp_id,))
        row = cursor.fetchone()
        if row:
            session["username"] = row[0]
    finally:
        close_db(conn, cursor)
    return redirect(url_for("employee_portal"))


@app.route("/my-portal")
@login_required
def employee_portal():
    emp_id = session.get("emp_id")
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        _ensure_enterprise_tables(cursor)

        cursor.execute("PRAGMA table_info(employees)")
        emp_cols = [c[1] for c in cursor.fetchall()]

        if not emp_id:
            cursor.execute("SELECT emp_id FROM employees WHERE status = 'Active' LIMIT 1")
            r = cursor.fetchone()
            if r:
                emp_id = r[0]
                session["emp_id"] = emp_id

        if not emp_id:
            flash("No employee profile found for portal view.", "error")
            return redirect(url_for("home"))

        cursor.execute("SELECT * FROM employees WHERE UPPER(TRIM(emp_id)) = UPPER(?)", (emp_id,))
        raw_emp = cursor.fetchone()
        if not raw_emp:
            flash(f"Employee {emp_id} was not found.", "error")
            return redirect(url_for("home"))

        ed = dict(zip(emp_cols, raw_emp))
        employee = (
            ed.get("emp_id", emp_id),
            ed.get("name", emp_id),
            float(ed.get("rate", 0.0) or 0.0),
            ed.get("type", "Full-Time"),
            ed.get("status", "Active"),
        )

        stats = {
            "attendance_rate": 0,
            "present_days": 0,
            "absent_days": 0,
            "score": 0,
            "rating": "No Logs",
            "total_hours": 0.0,
            "overtime_hours": 0.0,
        }
        try:
            metrics_res = _compute_performance_metrics(cursor, "")
            perf_list = metrics_res[0] if isinstance(metrics_res, (tuple, list)) and metrics_res else []
            matched = next((p for p in perf_list if str(p.get("emp_id", "")).upper() == str(emp_id).upper()), None)
            if matched:
                stats.update(matched)
        except Exception:
            pass

        cursor.execute("SELECT * FROM leaves WHERE UPPER(TRIM(emp_id)) = UPPER(?) ORDER BY id DESC", (emp_id,))
        my_leaves = cursor.fetchall()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = {r[0] for r in cursor.fetchall()}
        rec_table = "payroll_records" if "payroll_records" in tables else ("payroll" if "payroll" in tables else None)
        my_payslips = []
        if rec_table:
            cursor.execute(f"PRAGMA table_info({rec_table})")
            cols = [c[1] for c in cursor.fetchall()]
            if "emp_id" in cols:
                cursor.execute(f"SELECT * FROM {rec_table} WHERE UPPER(TRIM(emp_id)) = UPPER(?) ORDER BY rowid DESC", (emp_id,))
                for row in cursor.fetchall():
                    rd = dict(zip(cols, row))
                    b_pay = float(rd.get("basic_pay", rd.get("basic_salary", 0.0)) or 0.0)
                    o_pay = float(rd.get("overtime_pay", 0.0) or 0.0)
                    t_pay = float(rd.get("total_pay", rd.get("net_salary", b_pay + o_pay)) or 0.0)
                    my_payslips.append({
                        "month": rd.get("month", "N/A"),
                        "present_days": int(rd.get("present_days", 0) or 0),
                        "absent_days": int(rd.get("absent_days", 0) or 0),
                        "total_hours": float(rd.get("total_hours", 0.0) or 0.0),
                        "basic_pay": b_pay,
                        "overtime_pay": o_pay,
                        "total_pay": t_pay,
                    })

        return render_template(
            "employee_portal.html",
            employee=employee,
            stats=stats,
            my_leaves=my_leaves,
            my_payslips=my_payslips,
        )
    except sqlite3.Error as e:
        flash(f"Portal database error: {e}", "error")
        return redirect(url_for("home"))
    finally:
        close_db(conn, cursor)



@app.errorhandler(404)
def page_not_found(e):
    if request.path.startswith("/login"):
        return render_template("login.html"), 404
    return "<h2>404 - Page Not Found</h2><p><a href='/'>Return to VetanStack</a></p>", 404


@app.errorhandler(500)
def internal_server_error(e):
    if request.path.startswith("/login"):
        return render_template("login.html"), 500
    return f"<h2>500 - Internal Server Error</h2><p>{e}</p><p><a href='/'>Return to VetanStack</a></p>", 500










@app.before_request
def enforce_portal_access():
    if request.endpoint in {"login", "static", "health_check", None}:
        return None
    if request.path.startswith(("/login", "/static", "/health")):
        return None

    if session.get("role") == "Employee":
        allowed = {"employee_portal", "payslip_page", "leaves", "logout", "static", "health_check"}
        if request.endpoint not in allowed:
            return redirect(url_for("employee_portal"))
    return None






def _verify_password_value(stored_val, candidate_pwd):
    if stored_val is None or candidate_pwd is None:
        return False
    return str(stored_val) == str(candidate_pwd) or str(stored_val).strip() == str(candidate_pwd).strip()


def _migrate_plaintext_passwords(cursor):
    # Plain-text mode: do not hash passwords
    return None


def _ensure_default_admin(cursor):
    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
        if not cursor.fetchone():
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    role TEXT DEFAULT 'Admin'
                )
            """)
        cursor.execute("PRAGMA table_info(users)")
        cols = [c[1] for c in cursor.fetchall()]
        pwd_col = "password" if "password" in cols else ("password_hash" if "password_hash" in cols else None)
        if not pwd_col:
            return
        if "role" not in cols:
            cursor.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'Admin'")

        cursor.execute(f"SELECT id FROM users WHERE LOWER(TRIM(username)) = 'superadmin'")
        if not cursor.fetchone():
            cursor.execute(
                f"INSERT INTO users (username, {pwd_col}, role) VALUES (?, ?, ?)",
                ("superadmin", "super123", "Super Admin")
            )

        cursor.execute("SELECT COUNT(*) FROM users")
        if (cursor.fetchone()[0] or 0) == 0:
            cursor.execute(
                f"INSERT INTO users (username, {pwd_col}, role) VALUES (?, ?, ?)",
                ("admin", "admin123", "Admin")
            )
    except sqlite3.Error:
        pass




def _ensure_enterprise_tables(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leaves (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emp_id TEXT NOT NULL,
            leave_type TEXT NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            reason TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS hr_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            actor TEXT NOT NULL,
            role TEXT NOT NULL,
            action TEXT NOT NULL,
            details TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS locked_months (
            month TEXT PRIMARY KEY,
            locked_by TEXT,
            locked_at TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS salary_advances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emp_id TEXT NOT NULL,
            total_amount REAL NOT NULL,
            monthly_deduction REAL NOT NULL,
            remaining_amount REAL NOT NULL,
            note TEXT,
            created_at TEXT
        )
    """)

    # Additive column checks on employees (never drops or alters existing columns)
    cursor.execute("PRAGMA table_info(employees)")
    emp_cols = {c[1] for c in cursor.fetchall()}
    if "department" not in emp_cols:
        cursor.execute("ALTER TABLE employees ADD COLUMN department TEXT DEFAULT 'General'")
    if "designation" not in emp_cols:
        cursor.execute("ALTER TABLE employees ADD COLUMN designation TEXT DEFAULT 'Staff'")

    defaults = {
        "standard_shift_hours": "8.0",
        "overtime_rate": "100.0",
        "pf_percent": "0.0",
        "pt_amount": "0.0",
        "tds_percent": "0.0",
        "emp_default_pin": ""
    }
    for k, v in defaults.items():
        cursor.execute("INSERT OR IGNORE INTO hr_settings (key, value) VALUES (?, ?)", (k, v))


@app.route("/attendance/bulk", methods=["POST"])
@login_required
def bulk_attendance():
    bulk_date = (request.form.get("bulk_date") or "").strip() or datetime.date.today().isoformat()
    try:
        bulk_hours = float(request.form.get("bulk_hours") or 8.0)
    except ValueError:
        bulk_hours = 8.0

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        _ensure_enterprise_tables(cursor)

        cursor.execute("SELECT emp_id, name FROM employees WHERE status = 'Active'")
        active_emps = cursor.fetchall()
        if not active_emps:
            flash("No active employees found to log attendance.", "error")
            return redirect(url_for("attendance"))

        cursor.execute("SELECT emp_id FROM attendance WHERE date = ?", (bulk_date,))
        already_logged = {r[0] for r in cursor.fetchall()}

        cursor.execute("PRAGMA table_info(attendance)")
        att_cols_info = cursor.fetchall()
        att_cols = [c[1] for c in att_cols_info]

        added_count = 0
        for eid, ename in active_emps:
            if eid in already_logged:
                continue

            col_vals = {}
            if "emp_id" in att_cols:
                col_vals["emp_id"] = eid
            if "name" in att_cols:
                col_vals["name"] = ename
            if "emp_name" in att_cols:
                col_vals["emp_name"] = ename
            if "date" in att_cols:
                col_vals["date"] = bulk_date
            if "status" in att_cols:
                col_vals["status"] = "Present"
            if "hours" in att_cols:
                col_vals["hours"] = bulk_hours

            for _, cname, ctype, notnull, dflt_val, pk in att_cols_info:
                if pk or cname in col_vals or dflt_val is not None:
                    continue
                if notnull:
                    ctype_u = (ctype or "").upper()
                    col_vals[cname] = 0 if any(t in ctype_u for t in ("INT", "REAL", "NUM")) else ""

            cols_sql = ", ".join(col_vals.keys())
            placeholders = ", ".join(["?"] * len(col_vals))
            cursor.execute(
                f"INSERT INTO attendance ({cols_sql}) VALUES ({placeholders})",
                list(col_vals.values())
            )
            added_count += 1

        conn.commit()
        if added_count > 0:
            flash(f"Marked {added_count} active employee(s) Present ({bulk_hours}h) for {bulk_date}.", "success")
        else:
            flash(f"All active employees already have attendance logged for {bulk_date}.", "success")
        return redirect(url_for("attendance"))
    except sqlite3.Error as e:
        flash(f"Database error during bulk attendance: {e}", "error")
        return redirect(url_for("attendance"))
    finally:
        close_db(conn, cursor)


@app.route("/payroll/lock/<month>", methods=["POST"])
@login_required
def lock_payroll_month(month):
    clean_month = (month or "").strip()
    if not clean_month:
        return redirect(url_for("payroll"))
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        _ensure_enterprise_tables(cursor)
        cursor.execute(
            "INSERT OR REPLACE INTO locked_months (month, locked_by, locked_at) VALUES (?, ?, ?)",
            (clean_month, session.get("username", "Admin"), datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
        )
        conn.commit()
        flash(f"Payroll month {clean_month} is now finalized and locked.", "success")
        return redirect(url_for("payroll", month=clean_month))
    finally:
        close_db(conn, cursor)


@app.route("/payroll/unlock/<month>", methods=["POST"])
@login_required
def unlock_payroll_month(month):
    clean_month = (month or "").strip()
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        _ensure_enterprise_tables(cursor)
        cursor.execute("DELETE FROM locked_months WHERE month = ?", (clean_month,))
        conn.commit()
        flash(f"Payroll month {clean_month} unlocked for edits.", "success")
        return redirect(url_for("payroll", month=clean_month))
    finally:
        close_db(conn, cursor)


@app.route("/payroll/record/delete/<int:row_id>", methods=["POST"])
@login_required
def delete_test_payroll_record(row_id):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = {r[0] for r in cursor.fetchall()}
        rec_table = "payroll_records" if "payroll_records" in tables else ("payroll" if "payroll" in tables else None)
        if rec_table:
            cursor.execute(f"DELETE FROM {rec_table} WHERE rowid = ?", (row_id,))
            conn.commit()
            flash(f"Removed payroll record #{row_id}.", "success")
        return redirect(url_for("payroll_records"))
    finally:
        close_db(conn, cursor)


@app.route("/advances/add", methods=["POST"])
@login_required
def add_salary_advance():
    emp_id = (request.form.get("emp_id") or "").strip()
    note = (request.form.get("note") or "Salary Advance").strip()
    try:
        total_amt = float(request.form.get("total_amount") or 0)
        deduction = float(request.form.get("monthly_deduction") or 0)
    except ValueError:
        flash("Enter valid numbers for advance amount and monthly deduction.", "error")
        return redirect(url_for("payroll"))

    if not emp_id or total_amt <= 0:
        flash("Select an employee and positive advance amount.", "error")
        return redirect(url_for("payroll"))

    if deduction <= 0:
        deduction = total_amt

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        _ensure_enterprise_tables(cursor)
        cursor.execute(
            "INSERT INTO salary_advances (emp_id, total_amount, monthly_deduction, remaining_amount, note, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (emp_id, total_amt, deduction, total_amt, note, datetime.date.today().isoformat())
        )
        conn.commit()
        flash(f"Recorded salary advance of INR {total_amt:.2f} for {emp_id}.", "success")
        return redirect(url_for("payroll"))
    finally:
        close_db(conn, cursor)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = (request.form.get("password") or "").strip()

        if not username or not password:
            flash("Enter both username/ID and password.", "error")
            return render_template("login.html")

        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            _ensure_enterprise_tables(cursor)
            _ensure_default_admin(cursor)
            settings = _get_hr_settings(cursor)

            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
            if cursor.fetchone():
                cursor.execute("PRAGMA table_info(users)")
                ucols = [c[1] for c in cursor.fetchall()]
                user_col = "username" if "username" in ucols else ("email" if "email" in ucols else None)
                pwd_col = "password" if "password" in ucols else ("password_hash" if "password_hash" in ucols else None)
                role_col = "role" if "role" in ucols else None

                if user_col and pwd_col:
                    sel = f"{user_col}, {pwd_col}" + (f", {role_col}" if role_col else "")
                    cursor.execute(f"SELECT {sel} FROM users WHERE LOWER(TRIM({user_col})) = LOWER(?)", (username,))
                    urow = cursor.fetchone()
                    if urow and _verify_password_value(urow[1], password):
                        resolved_role = (urow[2] if (role_col and len(urow) > 2 and urow[2]) else "Admin")
                        if str(urow[0]).strip().lower() in {"superadmin", "my_superadmin"}:
                            resolved_role = "Super Admin"
                        session.clear()
                        session["user_id"] = urow[0]
                        session["username"] = urow[0]
                        session["role"] = resolved_role
                        _log_audit(cursor, "Sign In", f"{urow[0]} ({resolved_role}) signed in")
                        conn.commit()
                        return redirect(url_for("home"))

            cursor.execute("SELECT emp_id, name, status FROM employees WHERE UPPER(TRIM(emp_id)) = UPPER(?)", (username,))
            emp_row = cursor.fetchone()
            if emp_row:
                eid, ename, estatus = emp_row
                expected_pin = (settings.get("emp_default_pin") or "").strip() or eid
                if estatus == "Active" and password.lower() == expected_pin.lower():
                    session.clear()
                    session["user_id"] = eid
                    session["username"] = ename
                    session["role"] = "Employee"
                    session["emp_id"] = eid
                    _log_audit(cursor, "Employee Login", f"{ename} ({eid}) signed into Self-Service Portal")
                    conn.commit()
                    return redirect(url_for("employee_portal"))

            conn.commit()
            flash("Invalid username/ID or password. Default Super Admin: superadmin / super123", "error")
            return render_template("login.html")
        except sqlite3.Error as e:
            flash(f"Login database error: {e}", "error")
            return render_template("login.html")
        finally:
            close_db(conn, cursor)

    return render_template("login.html")



@app.route("/api/lan-url")
def api_lan_url():
    import socket
    from flask import jsonify, request
    port = request.host.split(":")[-1] if ":" in request.host else "5000"
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = socket.gethostbyname(socket.gethostname())
    finally:
        s.close()
    return jsonify({"url": f"http://{ip}:{port}", "ip": ip, "port": port})
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)