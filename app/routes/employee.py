from flask import Blueprint, request, redirect, url_for, render_template, abort, current_app
from sqlalchemy.exc import SQLAlchemyError
from app.models.employee import Employee
from app.models import db

employee_bp=Blueprint("employee",__name__)


REQUIRED_FIELDS = ("name", "email", "password", "salary", "department")


def _parse_employee_form(form):
    values = {}
    for field in REQUIRED_FIELDS:
        value = form.get(field, "").strip()
        if not value:
            abort(400, description=f"Missing required field: {field}")
        values[field] = value

    try:
        values["salary"] = float(values["salary"])
    except ValueError:
        abort(400, description="Salary must be a valid number")

    return values


def _commit_or_rollback(action):
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Database error while %s", action)
        abort(500, description=f"Could not {action} due to a database error")

# @employee_bp.route("/employee_home")
# def employees_list():
#     return "employee List"

# @employee_bp.route("/employee/add")
# def add_employee():
#     return "Add employee "

# @employee_bp.route("/employee/update")
# def update_employee():
#     return "Update employee"

# @employee_bp.route("/employee/delete")
# def delete_employee():
#     return "Delete employee"

# @employee_bp.route("/employee/<int:id>")
# def getEmployeebyId(id):
#     return f"Employee : {id}"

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
def employee_list():
    employees = Employee.query.all()
    return render_template("employee.html",employees=employees)


@employee_bp.route("/employee/add",methods=["POST","GET"])
def employeeAdd():

    if request.method == "POST":
        values = _parse_employee_form(request.form)
        employee=Employee(**values)

        db.session.add(employee)
        _commit_or_rollback("add employee")

        return redirect(url_for("employee.employee_list"))

    return render_template("add_employee.html")

@employee_bp.route("/employee/employeeDetail/<int:id>",methods=["GET"])
def employeeDetail(id):
    employee = Employee.query.get_or_404(id)

    return render_template("employee_detail.html",employee=employee)

@employee_bp.route("/employee/employeeUpdate/<int:id>",methods=["POST","GET"])
def employeeUpdate(id):
    employee=Employee.query.get_or_404(id)

    if request.method == "POST":
        values = _parse_employee_form(request.form)
        employee.name = values["name"]
        employee.email = values["email"]
        employee.password = values["password"]
        employee.salary = values["salary"]
        employee.department = values["department"]

        _commit_or_rollback("update employee")

        return redirect(url_for("employee.employee_list"))

    return render_template("update_employee.html",employee=employee)

@employee_bp.route("/employee/employeeDelete/<int:id>")
def employeeDelete(id):

    employee=Employee.query.get_or_404(id)

    db.session.delete(employee)
    _commit_or_rollback("delete employee")

    return redirect(url_for("employee.employee_list"))




