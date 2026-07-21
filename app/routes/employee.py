from flask import Blueprint, request, redirect, url_for, render_template
from app.models.employee import Employee
from app.models import db
from sqlalchemy import desc, asc, or_

employee_bp=Blueprint("employee",__name__)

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
    # Get parameters from request
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    search_query = request.args.get("search", "", type=str)
    sort_by = request.args.get("sort_by", "name", type=str)
    sort_order = request.args.get("sort_order", "asc", type=str)
    department_filter = request.args.get("department", "", type=str)
    min_salary = request.args.get("min_salary", "", type=str)
    max_salary = request.args.get("max_salary", "", type=str)
    
    # Validate per_page
    if per_page not in [5, 10]:
        per_page = 10
    
    # Start building query
    query = Employee.query
    
    # Apply search filter
    if search_query:
        search_query = f"%{search_query}%"
        query = query.filter(
            or_(
                Employee.name.ilike(search_query),
                Employee.email.ilike(search_query),
                Employee.department.ilike(search_query)
            )
        )
    
    # Apply department filter
    if department_filter:
        query = query.filter(Employee.department == department_filter)
    
    # Apply salary range filter
    if min_salary:
        try:
            min_salary_val = float(min_salary)
            query = query.filter(Employee.salary >= min_salary_val)
        except ValueError:
            min_salary = ""
    
    if max_salary:
        try:
            max_salary_val = float(max_salary)
            query = query.filter(Employee.salary <= max_salary_val)
        except ValueError:
            max_salary = ""
    
    # Apply sorting
    if sort_by == "name":
        order_col = Employee.name
    elif sort_by == "email":
        order_col = Employee.email
    elif sort_by == "department":
        order_col = Employee.department
    elif sort_by == "salary":
        order_col = Employee.salary
    else:
        order_col = Employee.name
    
    if sort_order == "desc":
        query = query.order_by(desc(order_col))
    else:
        query = query.order_by(asc(order_col))
    
    # Apply pagination
    paginated_employees = query.paginate(page=page, per_page=per_page, error_out=False)
    
    # Get all departments for filter dropdown
    all_departments = db.session.query(Employee.department).distinct().all()
    departments = [d[0] for d in all_departments if d[0]]
    
    context = {
        "employees": paginated_employees.items,
        "pagination": paginated_employees,
        "page": page,
        "per_page": per_page,
        "search_query": search_query.strip("%") if search_query else "",
        "sort_by": sort_by,
        "sort_order": sort_order,
        "department_filter": department_filter,
        "min_salary": min_salary,
        "max_salary": max_salary,
        "departments": departments,
        "total_records": paginated_employees.total
    }
    
    return render_template("employee.html", **context)


@employee_bp.route("/employee/add",methods=["POST","GET"])
def employeeAdd():

    if request.method == "POST":
        employee=Employee(
            name = request.form["name"],
            email = request.form["email"],
            password = request.form["password"],
            salary = request.form["salary"],
            department = request.form["department"]
        )

        db.session.add(employee)

        db.session.commit()
    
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
    
            employee.name = request.form["name"]
            employee.email = request.form["email"]
            employee.password = request.form["password"]
            employee.salary = request.form["salary"]
            employee.department = request.form["department"]

            db.session.commit()
    
            return redirect(url_for("employee.employee_list"))

    return render_template("update_employee.html",employee=employee)

@employee_bp.route("/employee/employeeDelete/<int:id>")
def employeeDelete(id):

    employee=Employee.query.get_or_404(id)

    db.session.delete(employee)
    db.session.commit()

    return redirect(url_for("employee.employee_list"))




