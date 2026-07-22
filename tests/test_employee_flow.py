import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models import db
from app.models.employee import Employee, LeaveRequest, UpdateHistory


@pytest.fixture()
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SECRET_KEY": "test-secret",
        "WTF_CSRF_ENABLED": False,
    })

    with app.app_context():
        db.drop_all()
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def login_as_admin(client):
    with client.session_transaction() as session:
        session["user_id"] = "admin"
        session["user_name"] = "Administrator"
        session["is_admin"] = True


def login_as_employee(client, employee_id, employee_name):
    with client.session_transaction() as session:
        session["user_id"] = employee_id
        session["user_name"] = employee_name
        session["is_admin"] = False


def test_duplicate_email_rejected(client):
    with client.application.app_context():
        db.session.add(Employee(name='A', email='dup@example.com', salary=1000, department='IT', position='Developer', status='Active'))
        db.session.commit()

        duplicate = Employee(name='B', email='dup@example.com', salary=1500, department='IT', position='Developer', status='Active')
        db.session.add(duplicate)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            assert True
        else:
            assert False


def test_unauthenticated_user_is_sent_to_login(client):
    response = client.get("/home", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers.get("Location") == "/login"


def test_employee_cannot_access_admin_routes(client):
    employee = Employee(name='Bob', email='bob@example.com', salary=2000, department='HR', position='Analyst', status='Active')
    with client.application.app_context():
        db.session.add(employee)
        db.session.commit()
        db.session.refresh(employee)
        employee_id = employee.id

    login_as_employee(client, employee_id, employee.name)

    response = client.get("/employee/list", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers.get("Location") == "/login"


def test_root_redirects_to_login_page(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers.get("Location") == "/login"


def test_employee_cannot_access_admin_pages(client):
    employee = Employee(name='Bob', email='bob@example.com', salary=8000, department='HR', position='Associate', status='Active')
    with client.application.app_context():
        db.session.add(employee)
        db.session.commit()
        db.session.refresh(employee)
        employee_id = employee.id

    login_as_employee(client, employee_id, employee.name)

    response = client.get("/employee/list", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers.get("Location") == "/employee/portal"


def test_admin_can_add_update_and_delete_employee(client):
    login_as_admin(client)

    response = client.post("/employee/add", data={
        "name": "Jane Doe",
        "email": "jane@example.com",
        "password": "secret123",
        "salary": "12000",
        "department": "IT",
        "position": "Developer",
        "date_of_joining": "2025-01-01",
        "status": "Active"
    }, follow_redirects=False)

    assert response.status_code == 302
    assert response.headers.get("Location") == "/employee/list"
    assert Employee.query.count() == 1

    list_response = client.get("/employee/list")
    assert list_response.status_code == 200
    assert b"Jane Doe" in list_response.data

    employee = Employee.query.first()
    update_response = client.post(f"/employee/employeeUpdate/{employee.id}", data={
        "name": "Jane Smith",
        "email": "jane@example.com",
        "password": "secret123",
        "salary": "13000",
        "department": "IT",
        "position": "Lead Developer",
        "date_of_joining": "2025-01-01",
        "status": "Active",
        "update_message": "Promoted to team lead"
    }, follow_redirects=False)

    assert update_response.status_code == 302
    assert Employee.query.get(employee.id).name == "Jane Smith"
    assert Employee.query.get(employee.id).position == "Lead Developer"

    history = UpdateHistory.query.filter_by(entity_type="employee", entity_id=employee.id).order_by(UpdateHistory.created_at.desc()).first()
    assert history is not None
    assert "updated" in history.action.lower()
    assert history.message == "Promoted to team lead"
    assert "salary" in history.description.lower()
    assert f"Employee #{employee.id}" in history.description

    delete_response = client.get(f"/employee/employeeDelete/{employee.id}", follow_redirects=False)
    assert delete_response.status_code == 302
    assert Employee.query.get(employee.id) is None


def test_leave_update_creates_history_entry(client):
    login_as_admin(client)

    employee = Employee(name='Alice', email='alice@example.com', salary=5000, department='HR', position='Analyst', status='Active')
    with client.application.app_context():
        db.session.add(employee)
        db.session.commit()
        db.session.refresh(employee)

    leave_request = LeaveRequest(employee_id=employee.id, reason='Vacation', start_date='2026-07-20', end_date='2026-07-22', status='Pending')
    with client.application.app_context():
        db.session.add(leave_request)
        db.session.commit()
        db.session.refresh(leave_request)

    response = client.post(f"/employee/admin/leave-requests/{leave_request.id}/approve", data={
        "message": "Approved for family trip"
    }, follow_redirects=False)

    assert response.status_code == 302

    history = UpdateHistory.query.filter_by(entity_type="leave_request", entity_id=leave_request.id).order_by(UpdateHistory.created_at.desc()).first()
    assert history is not None
    assert history.message == "Approved for family trip"
    assert history.action == "leave_status_updated"
    assert f"Employee #{employee.id}" in history.description
