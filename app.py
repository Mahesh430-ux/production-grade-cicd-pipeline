from flask import Flask, jsonify, request
from psycopg2.errors import UniqueViolation

from employee_db import (
    create_employee,
    get_all_employees,
    get_employee_by_id,
    update_employee,
    delete_employee
)

app = Flask(__name__)


# Convert database records into JSON-friendly dictionaries
def employee_to_dict(employee):
    return {
        "id": employee[0],
        "name": employee[1],
        "email": employee[2],
        "department": employee[3],
        "salary": str(employee[4]),
        "created_at": employee[5].isoformat()
    }


# Validate incoming employee information
def validate_employee_data(data):

    if not isinstance(data, dict):
        return None, "A JSON object is required"

    required_fields = ["name", "email", "department", "salary"]

    for field in required_fields:
        if field not in data or data[field] is None:
            return None, f"{field} is required"

    for field in ["name", "email", "department"]:
        if not isinstance(data[field], str) or not data[field].strip():
            return None, f"{field} must be a non-empty string"

    try:
        salary = float(data["salary"])

        if salary < 0:
            return None, "Salary cannot be negative"

    except (ValueError, TypeError):
        return None, "Salary must be a valid number"

    return {
        "name": data["name"].strip(),
        "email": data["email"].strip(),
        "department": data["department"].strip(),
        "salary": salary
    }, None


# HOME API
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Welcome to Employee Management System",
        "status": "Application is running"
    }), 200


# HEALTH CHECK API
@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy"
    }), 200


# GET ALL EMPLOYEES
@app.route("/employees", methods=["GET"])
def get_employees():

    employees = get_all_employees()

    employee_list = [
        employee_to_dict(employee)
        for employee in employees
    ]

    return jsonify({
        "total": len(employee_list),
        "employees": employee_list
    }), 200


# GET EMPLOYEE BY ID
@app.route("/employees/<int:employee_id>", methods=["GET"])
def get_employee(employee_id):

    employee = get_employee_by_id(employee_id)

    if employee is None:
        return jsonify({
            "error": "Employee not found"
        }), 404

    return jsonify({
        "employee": employee_to_dict(employee)
    }), 200


# CREATE NEW EMPLOYEE
@app.route("/employees", methods=["POST"])
def add_employee():

    data = request.get_json(silent=True)

    employee_data, error = validate_employee_data(data)

    if error:
        return jsonify({"error": error}), 400

    try:
        employee = create_employee(
            employee_data["name"],
            employee_data["email"],
            employee_data["department"],
            employee_data["salary"]
        )

        return jsonify({
            "message": "Employee created successfully",
            "employee": employee_to_dict(employee)
        }), 201

    except UniqueViolation:
        return jsonify({
            "error": "An employee with this email already exists"
        }), 409


# UPDATE EMPLOYEE
@app.route("/employees/<int:employee_id>", methods=["PUT"])
def update_employee_api(employee_id):

    data = request.get_json(silent=True)

    employee_data, error = validate_employee_data(data)

    if error:
        return jsonify({"error": error}), 400

    try:
        employee = update_employee(
            employee_id,
            employee_data["name"],
            employee_data["email"],
            employee_data["department"],
            employee_data["salary"]
        )

        if employee is None:
            return jsonify({
                "error": "Employee not found"
            }), 404

        return jsonify({
            "message": "Employee updated successfully",
            "employee": {
                "id": employee[0],
                "name": employee[1],
                "email": employee[2],
                "department": employee[3],
                "salary": str(employee[4])
            }
        }), 200

    except UniqueViolation:
        return jsonify({
            "error": "An employee with this email already exists"
        }), 409


# DELETE EMPLOYEE
@app.route("/employees/<int:employee_id>", methods=["DELETE"])
def delete_employee_api(employee_id):

    try:
        deleted_employee = delete_employee(employee_id)

        if deleted_employee is None:
            return jsonify({
                "error": "Employee not found"
            }), 404

        return jsonify({
            "message": "Employee deleted successfully",
            "employee_id": deleted_employee[0]
        }), 200

    except Exception:
        app.logger.exception("Failed to delete employee")

        return jsonify({
            "error": "An internal server error occurred"
        }), 500


# APPLICATION STARTUP
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
