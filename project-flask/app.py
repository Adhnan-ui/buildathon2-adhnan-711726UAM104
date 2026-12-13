
from flask import Flask, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# Database setup
def create_database():
    conn = sqlite3.connect("payroll.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            department TEXT,
            designation TEXT,
            basic REAL,
            hra REAL,
            allowance REAL,
            pf REAL,
            net_salary REAL
        )
    """)
    conn.commit()
    conn.close()

create_database()

# Database connection
def get_db():
    conn = sqlite3.connect("payroll.db")
    conn.row_factory = sqlite3.Row
    return conn

# Common HTML design
def page(content):
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Employee Payroll System</title>
        <style>
            body {
                font-family: Arial;
                background: #f0f4f8;
                margin: 0;
                color: #263445;
            }
            header {
                background: #172b4d;
                color: white;
                padding: 22px;
                text-align: center;
            }
            nav {
                background: #243f68;
                padding: 15px;
                text-align: center;
            }
            nav a {
                color: white;
                text-decoration: none;
                margin: 15px;
                font-weight: bold;
            }
            .container {
                width: 85%;
                margin: 30px auto;
                background: white;
                padding: 25px;
                border-radius: 10px;
                box-shadow: 0 3px 12px #ccd3df;
            }
            input, select {
                width: 95%;
                padding: 12px;
                margin: 10px 0;
                border: 1px solid #ccc;
                border-radius: 5px;
            }
            button {
                background: #1976d2;
                color: white;
                padding: 12px 20px;
                border: none;
                border-radius: 5px;
                cursor: pointer;
            }
            button:hover {
                background: #12569b;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
            }
            th, td {
                padding: 12px;
                border: 1px solid #ddd;
                text-align: center;
            }
            th {
                background: #172b4d;
                color: white;
            }
            .card {
                display: inline-block;
                background: #e3f2fd;
                padding: 20px;
                margin: 10px;
                width: 200px;
                border-radius: 8px;
                text-align: center;
            }
            .salary {
                line-height: 2;
            }
            footer {
                text-align: center;
                background: #172b4d;
                color: white;
                padding: 15px;
                margin-top: 40px;
            }
        </style>
    </head>
    <body>
        <header>
            <h1>EMPLOYEE PAYROLL MANAGEMENT SYSTEM</h1>
            <p>Professional Employee Salary Management</p>
        </header>
        <nav>
            <a href="/">Dashboard</a>
            <a href="/add">Add Employee</a>
            <a href="/employees">Employees</a>
        </nav>
        <div class="container">
            """ + content + """
        </div>
        <footer>
            Python Flask | Employee Payroll Management System
        </footer>
    </body>
    </html>
    """

# Dashboard
@app.route("/")
def home():
    conn = get_db()

    total = conn.execute(
        "SELECT COUNT(*) FROM employees"
    ).fetchone()[0]

    salary = conn.execute(
        "SELECT SUM(net_salary) FROM employees"
    ).fetchone()[0]

    employees = conn.execute(
        "SELECT * FROM employees ORDER BY id DESC LIMIT 5"
    ).fetchall()

    conn.close()

    content = f"""
    <h2>Dashboard</h2>
    <p>Welcome to Employee Payroll Management System</p>

    <div class="card">
        <h3>Total Employees</h3>
        <h2>{total}</h2>
    </div>

    <div class="card">
        <h3>Monthly Salary</h3>
        <h2>₹{salary or 0:.2f}</h2>
    </div>

    <h2>Recently Added Employees</h2>
    <table>
        <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Department</th>
            <th>Designation</th>
        </tr>
    """

    for emp in employees:
        content += f"""
        <tr>
            <td>{emp['id']}</td>
            <td>{emp['name']}</td>
            <td>{emp['department']}</td>
            <td>{emp['designation']}</td>
        </tr>
        """

    content += "</table>"

    return page(content)

# Add employee
@app.route("/add", methods=["GET", "POST"])
def add_employee():

    if request.method == "POST":
        name = request.form["name"]
        department = request.form["department"]
        designation = request.form["designation"]
        basic = float(request.form["basic"])

        hra = basic * 0.20
        allowance = basic * 0.10
        pf = basic * 0.12
        net_salary = basic + hra + allowance - pf

        conn = get_db()
        conn.execute("""
            INSERT INTO employees
            (name, department, designation,
             basic, hra, allowance, pf, net_salary)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            name, department, designation,
            basic, hra, allowance, pf, net_salary
        ))
        conn.commit()
        conn.close()

        return redirect(url_for("employees"))

    content = """
    <h2>Add New Employee</h2>

    <form method="POST">
        <label>Employee Name</label>
        <input type="text" name="name" required>

        <label>Department</label>
        <select name="department">
            <option>CSE</option>
            <option>IT</option>
            <option>HR</option>
            <option>Finance</option>
            <option>Marketing</option>
        </select>

        <label>Designation</label>
        <input type="text" name="designation" required>

        <label>Basic Salary</label>
        <input type="number" name="basic"
               min="1" step="0.01" required>

        <button type="submit">Save Employee</button>
    </form>
    """

    return page(content)

# View and search employees
@app.route("/employees")
def employees():
    search = request.args.get("search", "")

    conn = get_db()
    data = conn.execute("""
        SELECT * FROM employees
        WHERE name LIKE ? OR CAST(id AS TEXT) LIKE ?
    """, ("%" + search + "%", "%" + search + "%")).fetchall()
    conn.close()

    content = """
    <h2>Employee Records</h2>

    <form method="GET">
        <input type="text" name="search"
               placeholder="Search by Name or ID"
               value="{}">
        <button type="submit">Search</button>
    </form>
    """.format(search)

    content += """
    <table>
        <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Department</th>
            <th>Designation</th>
            <th>Basic Salary</th>
            <th>Action</th>
        </tr>
    """

    for emp in data:
        content += f"""
        <tr>
            <td>{emp['id']}</td>
            <td>{emp['name']}</td>
            <td>{emp['department']}</td>
            <td>{emp['designation']}</td>
            <td>₹{emp['basic']:.2f}</td>
            <td>
                <a href="/salary/{emp['id']}">Salary Slip</a>
                <form method="POST"
                      action="/delete/{emp['id']}"
                      style="display:inline">
                    <button type="submit">Delete</button>
                </form>
            </td>
        </tr>
        """

    content += "</table>"

    return page(content)

# Salary slip
@app.route("/salary/<int:id>")
def salary(id):
    conn = get_db()

    emp = conn.execute(
        "SELECT * FROM employees WHERE id=?",
        (id,)
    ).fetchone()

    conn.close()

    if emp is None:
        return page("<h2>Employee not found</h2>"), 404

    content = f"""
    <h2>Employee Salary Slip</h2>

    <div class="salary">
        <h3>{emp['name']}</h3>
        <p>Employee ID: {emp['id']}</p>
        <p>Department: {emp['department']}</p>
        <p>Designation: {emp['designation']}</p>
        <hr>
        <p>Basic Salary: ₹{emp['basic']:.2f}</p>
        <p>HRA: ₹{emp['hra']:.2f}</p>
        <p>Allowance: ₹{emp['allowance']:.2f}</p>
        <p>PF Deduction: ₹{emp['pf']:.2f}</p>
        <hr>
        <h2>Net Salary: ₹{emp['net_salary']:.2f}</h2>
    </div>

    <button onclick="window.print()">Print Salary Slip</button>
    """

    return page(content)

# Delete employee
@app.route("/delete/<int:id>", methods=["POST"])
def delete_employee(id):
    conn = get_db()
    conn.execute(
        "DELETE FROM employees WHERE id=?",
        (id,)
    )
    conn.commit()
    conn.close()

    return redirect(url_for("employees"))

if __name__ == "__main__":
    app.run(debug=True)
