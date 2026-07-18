from flask import Blueprint, request, redirect, url_for,render_template

employee_bp=Blueprint("employee",__name__)

@employee_bp.route("/employee_home")
def employee_list():
    return "employee List"

@employee_bp.route("/employee/add")
def add_employee():
    return "Add employee "

@employee_bp.route("/employee/update")
def update_employee():
    return "Update employee"

@employee_bp.route("/employee/delete")
def delete_employee():
    return "Delete employee"

@employee_bp.route("/employee/<int:id>")
def getEmployeebyId(id):
    return f"Employee : {id}"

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

@employee_bp.route("/employee/register",methods=["POST"])
def registered_employee():
    data=request.get_json()

    name=data["name"]
    department=data["department"]
    salary=data["salary"]

    return f"Name={name} Department={department} Salary={salary}"

@employee_bp.route("/employee/list")
def employees_list():
    employees=[
        {
            "name":"HKj04",
            "salary":100000
         },
        {
            "name":"TheHKj04",
            "salary":700000
         }
    ]
    return render_template("employee.html",employees=employees)