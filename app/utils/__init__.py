from flask import request

EMPLOYEE_FIELDS = ("name", "email", "password", "salary", "department")


def get_employee_form_data():
    """Collect the employee fields submitted through a form."""
    return {field: request.form[field] for field in EMPLOYEE_FIELDS}
