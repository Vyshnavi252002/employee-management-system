from flask import Flask, render_template, request, redirect, jsonify, session, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = "employee_secret_key"

# MySQL Connection
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Vyshnavi@25",
        database="employees_db"
    )

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            session['user'] = username
            return redirect('/')

    return render_template('login.html')


# Logout
@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/login')


# Home Page
@app.route('/')
def index():

    conn = get_connection()
    cursor = conn.cursor()

    search = request.args.get('search')

    if search:
        cursor.execute("""
            SELECT * FROM employee
            WHERE name LIKE %s
            OR email LIKE %s
        """, ('%' + search + '%', '%' + search + '%'))
    else:
        cursor.execute("SELECT * FROM employee")

    employees = cursor.fetchall()

    conn.close()

    return render_template("index.html", employees=employees)


import re

@app.route('/add', methods=['GET', 'POST'])
def add_employee():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        department = request.form['department']
        salary = request.form['salary']

        if not name or not email or not phone:
            flash("All fields are required")
            return redirect('/add')

        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        if not re.match(email_pattern, email):
            flash("Invalid Email Format")
            return redirect('/add')

        if not phone.isdigit() or len(phone) != 10:
            flash("Phone number must contain 10 digits")
            return redirect('/add')

        if float(salary) <= 0:
            flash("Salary must be greater than 0")
            return redirect('/add')

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM employee WHERE email=%s",
            (email,)
        )

        existing_employee = cursor.fetchone()

        if existing_employee:
            conn.close()
            flash("Employee with this email already exists")
            return redirect('/add')

        cursor.execute("""
            INSERT INTO employee
            (name, email, phone, department, salary)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            name,
            email,
            phone,
            department,
            salary
        ))

        conn.commit()
        conn.close()

        flash("Employee Added Successfully")
        return redirect('/')

    return render_template('add_employee.html')

# Edit Employee
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_employee(id):

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        department = request.form['department']
        salary = request.form['salary']

        cursor.execute("""
            UPDATE employee
            SET name=%s,
                email=%s,
                phone=%s,
                department=%s,
                salary=%s
            WHERE employee_id=%s
        """, (name, email, phone, department, salary, id))

        conn.commit()
        conn.close()

        return redirect('/')

    cursor.execute(
        "SELECT * FROM employee WHERE employee_id=%s",
        (id,)
    )

    employee = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_employee.html",
        employee=employee
    )


# Delete Employee
@app.route('/delete/<int:id>')
def delete_employee(id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM employee WHERE employee_id=%s",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/')


# Departments
@app.route('/departments', methods=['GET', 'POST'])
def departments():

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == 'POST':

        department_name = request.form['department_name']

        cursor.execute(
            "INSERT INTO department (department_name) VALUES (%s)",
            (department_name,)
        )

        conn.commit()

    cursor.execute("SELECT * FROM department")
    departments = cursor.fetchall()

    conn.close()

    return render_template(
        'departments.html',
        departments=departments
    )


# Dashboard
@app.route('/dashboard')
def dashboard():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM employee")
    total_employees = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM department")
    total_departments = cursor.fetchone()[0]

    cursor.execute("""
        SELECT name, salary
        FROM employee
        ORDER BY salary DESC
        LIMIT 1
    """)
    highest_salary_employee = cursor.fetchone()

    cursor.execute("SELECT AVG(salary) FROM employee")
    average_salary = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'dashboard.html',
        total_employees=total_employees,
        total_departments=total_departments,
        highest_salary_employee=highest_salary_employee,
        average_salary=average_salary
    )


# =========================
# REST APIs
# =========================

@app.route('/api/employees', methods=['GET'])
def api_get_employees():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM employee")
    employees = cursor.fetchall()

    conn.close()

    return jsonify(employees)


@app.route('/api/employees/<int:id>', methods=['GET'])
def api_get_employee(id):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM employee WHERE employee_id=%s",
        (id,)
    )

    employee = cursor.fetchone()

    conn.close()

    return jsonify(employee)


@app.route('/api/employees', methods=['POST'])
def api_add_employee():

    data = request.get_json()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO employee
        (name,email,phone,department,salary,joining_date)
        VALUES (%s,%s,%s,%s,%s,%s)
    """, (
        data['name'],
        data['email'],
        data['phone'],
        data['department'],
        data['salary'],
        data['joining_date']
    ))

    conn.commit()
    conn.close()

    return jsonify({"message": "Employee Added"})


@app.route('/api/employees/<int:id>', methods=['PUT'])
def api_update_employee(id):

    data = request.get_json()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE employee
        SET name=%s,
            email=%s,
            phone=%s,
            department=%s,
            salary=%s,
            joining_date=%s
        WHERE employee_id=%s
    """, (
        data['name'],
        data['email'],
        data['phone'],
        data['department'],
        data['salary'],
        data['joining_date'],
        id
    ))

    conn.commit()
    conn.close()

    return jsonify({"message": "Employee Updated"})


@app.route('/api/employees/<int:id>', methods=['DELETE'])
def api_delete_employee(id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM employee WHERE employee_id=%s",
        (id,)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Employee Deleted"})


@app.route('/api/departments', methods=['GET'])
def api_departments():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM department")
    departments = cursor.fetchall()

    conn.close()

    return jsonify(departments)


@app.route('/api/dashboard', methods=['GET'])
def api_dashboard():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM employee")
    total_employees = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM department")
    total_departments = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(salary) FROM employee")
    average_salary = cursor.fetchone()[0]

    conn.close()

    return jsonify({
        "total_employees": total_employees,
        "total_departments": total_departments,
        "average_salary": float(average_salary) if average_salary else 0
    })


if __name__ == '__main__':
    app.run(debug=True)