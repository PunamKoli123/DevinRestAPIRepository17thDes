import pytest
from fastapi.testclient import TestClient

import main
from main import app, employees


@pytest.fixture(autouse=True)
def clear_employees():
    employees.clear()
    main.next_id = 1
    yield
    employees.clear()


client = TestClient(app)

VALID_EMPLOYEE = {
    "name": "Jane Doe",
    "email": "jane.doe@example.com",
    "department": "Engineering",
    "salary": 75000.0,
}


def create_employee(**overrides):
    payload = {**VALID_EMPLOYEE, **overrides}
    return client.post("/employees", json=payload)


def test_create_employee():
    response = create_employee()
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["name"] == "Jane Doe"
    assert data["email"] == "jane.doe@example.com"
    assert data["department"] == "Engineering"
    assert data["salary"] == 75000.0


def test_create_employee_assigns_incrementing_ids():
    first = create_employee().json()
    second = create_employee(name="John Smith").json()
    assert second["id"] == first["id"] + 1


def test_create_employee_invalid_email():
    response = create_employee(email="not-an-email")
    assert response.status_code == 422


def test_create_employee_missing_field():
    response = client.post("/employees", json={"name": "Jane Doe"})
    assert response.status_code == 422


def test_create_employee_invalid_salary():
    response = create_employee(salary=-100)
    assert response.status_code == 422


def test_list_employees_empty():
    response = client.get("/employees")
    assert response.status_code == 200
    assert response.json() == []


def test_list_employees():
    create_employee()
    create_employee(name="John Smith", email="john@example.com")
    response = client.get("/employees")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_employee():
    created = create_employee().json()
    response = client.get(f"/employees/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_get_employee_not_found():
    response = client.get("/employees/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Employee not found"


def test_update_employee():
    created = create_employee().json()
    response = client.put(
        f"/employees/{created['id']}",
        json={"department": "Product", "salary": 90000.0},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["department"] == "Product"
    assert data["salary"] == 90000.0
    assert data["name"] == "Jane Doe"  # unchanged


def test_update_employee_not_found():
    response = client.put("/employees/999", json={"name": "Nobody"})
    assert response.status_code == 404


def test_update_employee_invalid_data():
    created = create_employee().json()
    response = client.put(f"/employees/{created['id']}", json={"salary": -5})
    assert response.status_code == 422


def test_delete_employee():
    created = create_employee().json()
    response = client.delete(f"/employees/{created['id']}")
    assert response.status_code == 204
    assert client.get(f"/employees/{created['id']}").status_code == 404


def test_delete_employee_not_found():
    response = client.delete("/employees/999")
    assert response.status_code == 404
