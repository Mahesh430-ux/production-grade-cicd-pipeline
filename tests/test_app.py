import pytest
import app as app_module

from datetime import datetime
from decimal import Decimal


# Sample employee record for testing
EMPLOYEE = (
    2,
    "Rahul Sharma",
    "rahul001@example.com",
    "Engineering",
    Decimal("55000.00"),
    datetime(2026, 12, 9, 16, 11, 9)
)


@pytest.fixture
def client():
    app_module.app.config["TESTING"] = True

    with app_module.app.test_client() as client:
        yield client


# Test homepage
def test_homepage(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json["status"] == "Application is running"


# Test health endpoint
def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"


# Test retrieving all employees
def test_get_all_employees(client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_all_employees",
        lambda: [EMPLOYEE]
    )

    response = client.get("/employees")

    assert response.status_code == 200
    assert response.json["total"] == 1
    assert response.json["employees"][0]["name"] == "Rahul Sharma"


# Test retrieving employee by ID
def test_get_employee_by_id(client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_employee_by_id",
        lambda employee_id: EMPLOYEE
    )

    response = client.get("/employees/2")

    assert response.status_code == 200
    assert response.json["employee"]["id"] == 2


# Test employee not found
def test_employee_not_found(client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_employee_by_id",
        lambda employee_id: None
    )

    response = client.get("/employees/999")

    assert response.status_code == 404


# Test creating employee
def test_create_employee(client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "create_employee",
        lambda *args: EMPLOYEE
    )

    response = client.post(
        "/employees",
        json={
            "name": "Rahul Sharma",
            "email": "rahul001@example.com",
            "department": "Engineering",
            "salary": 55000
        }
    )

    assert response.status_code == 201
    assert response.json["message"] == "Employee created successfully"


# Test updating employee
def test_update_employee(client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "update_employee",
        lambda *args: (
            2,
            "Rahul Sharma",
            "rahul001@example.com",
            "Engineering",
            Decimal("60000.00")
        )
    )

    response = client.put(
        "/employees/2",
        json={
            "name": "Rahul Sharma",
            "email": "rahul001@example.com",
            "department": "Engineering",
            "salary": 60000
        }
    )

    assert response.status_code == 200
    assert response.json["employee"]["salary"] == "60000.00"


# Test deleting employee
def test_delete_employee(client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "delete_employee",
        lambda employee_id: (employee_id,)
    )

    response = client.delete("/employees/2")

    assert response.status_code == 200
    assert response.json["message"] == "Employee deleted successfully"


# Test invalid employee data
def test_invalid_employee_data(client):
    response = client.post(
        "/employees",
        json={
            "name": "Rahul Sharma"
        }
    )

    assert response.status_code == 400
