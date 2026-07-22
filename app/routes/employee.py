from flask import Blueprint, request, redirect, url_for, render_template, session
from app.models.employee import Employee
from app.models import db
from sqlalchemy import desc, asc, or_
from datetime import datetime

employee_bp=Blueprint("employee",__name__)


def login_required(view):
    def wrapped(*args, **kwargs):
        if session.get('is_admin') is not True:
            return redirect(url_for('auth.login'))
        return view(*args, **kwargs)
    wrapped.__name__ = view.__name__
    return wrapped

@employee_bp.route("/employee/<int:id>/<string:name>")
def searchByNameId(id,name):
    return f"ID : {id} Name : {name}"

@employee_bp.route("/employee")
def displaySpecific():
    department=request.args.get("department")
    page=request.args.get("page")

    return f"Department: {department} Page : {page}"

@employee_bp.route("/employeeDepartment")
def gotodept():
    return redirect (url_for("department.departmentHome"))

@employee_bp.route("/employee/register")
def register_employee():
    return render_template("add_employee.html")


@employee_bp.route("/employee/list")
@login_required
def employee_list():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    search_query = request.args.get("search", "", type=str).strip()
    sort_by = request.args.get("sort_by", "id", type=str)
    sort_order = request.args.get("sort_order", "asc", type=str)
    department_filter = request.args.get("department", "", type=str).strip()
    status_filter = request.args.get("status", "", type=str).strip()
    min_salary = request.args.get("min_salary", "", type=str).strip()
    max_salary = request.args.get("max_salary", "", type=str).strip()

    if per_page not in [5, 10]:
        per_page = 10

    query = Employee.query

    if search_query:
        search_pattern = f"%{search_query}%"
        query = query.filter(
            or_(
                Employee.name.ilike(search_pattern),
                Employee.email.ilike(search_pattern),
                Employee.department.ilike(search_pattern),
                Employee.position.ilike(search_pattern)
            )
        )

    if department_filter:
        query = query.filter(Employee.department == department_filter)

    if status_filter:
        query = query.filter(Employee.status == status_filter)

    if min_salary:
        try:
            query = query.filter(Employee.salary >= float(min_salary))
        except ValueError:
            min_salary = ""

    if max_salary:
        try:
            query = query.filter(Employee.salary <= float(max_salary))
        except ValueError:
            max_salary = ""

    sort_columns = {
        "id": Employee.id,
        "name": Employee.name,
        "email": Employee.email,
        "department": Employee.department,
        "salary": Employee.salary,
        "position": Employee.position,
        "date_of_joining": Employee.date_of_joining,
        "status": Employee.status,
    }
    order_col = sort_columns.get(sort_by, Employee.id)

    if sort_order == "desc":
        query = query.order_by(desc(order_col))
    else:
        query = query.order_by(asc(order_col))

    paginated_employees = query.paginate(page=page, per_page=per_page, error_out=False)

    departments = [row[0] for row in db.session.query(Employee.department).distinct().all() if row[0]]
    statuses = [row[0] for row in db.session.query(Employee.status).distinct().all() if row[0]]

    context = {
        "employees": paginated_employees.items,
        "pagination": paginated_employees,
        "page": page,
        "per_page": per_page,
        "search_query": search_query,
        "sort_by": sort_by,
        "sort_order": sort_order,
        "department_filter": department_filter,
        "status_filter": status_filter,
        "min_salary": min_salary,
        "max_salary": max_salary,
        "departments": departments,
        "statuses": statuses,
        "total_records": paginated_employees.total
    }

    return render_template("employee.html", **context)


@employee_bp.route("/employee/add",methods=["POST","GET"])
@login_required
def employeeAdd():

    if request.method == "POST":
        employee=Employee(
            name = request.form["name"],
            email = request.form["email"],
            salary = request.form["salary"],
            department = request.form["department"],
            position = request.form.get("position", "Employee"),
            date_of_joining = datetime.strptime(request.form["date_of_joining"], "%Y-%m-%d").date() if request.form.get("date_of_joining") else datetime.today().date(),
            status = request.form.get("status", "Active")
        )

        db.session.add(employee)
        db.session.commit()

        return redirect(url_for("employee.employee_list"))

    return render_template("add_employee.html")

@employee_bp.route("/employee/employeeDetail/<int:id>",methods=["GET"])
@login_required
def employeeDetail(id):
    employee = Employee.query.get_or_404(id)

    return render_template("employee_detail.html",employee=employee)

@employee_bp.route("/employee/employeeUpdate/<int:id>",methods=["POST","GET"])
@login_required
def employeeUpdate(id):
    employee=Employee.query.get_or_404(id)

    if request.method == "POST":
            employee.name = request.form["name"]
            employee.email = request.form["email"]
            employee.salary = request.form["salary"]
            employee.department = request.form["department"]
            employee.position = request.form.get("position", employee.position)
            employee.date_of_joining = datetime.strptime(request.form["date_of_joining"], "%Y-%m-%d").date() if request.form.get("date_of_joining") else employee.date_of_joining
            employee.status = request.form.get("status", employee.status)

            db.session.commit()

            return redirect(url_for("employee.employee_list"))

    return render_template("update_employee.html",employee=employee)

@employee_bp.route("/employee/employeeDelete/<int:id>")
@login_required
def employeeDelete(id):

    employee=Employee.query.get_or_404(id)

    db.session.delete(employee)
    db.session.commit()

    return redirect(url_for("employee.employee_list"))




