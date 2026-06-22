from flask import render_template, request
from app import app
from database import get_db_connection


@app.route("/edit/<int:id>")
def edit_employee(id):

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM employees WHERE employee_id=%s",
        (id,)
    )

    employee = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_employee.html",
        employee=employee
    )


@app.route("/search")
def search_employee():

    keyword = request.args.get("keyword")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM employees WHERE name LIKE %s",
        ('%' + keyword + '%',)
    )

    employees = cursor.fetchall()

    conn.close()

    return render_template(
        "index.html",
        employees=employees
    )