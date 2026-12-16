from db import get_db_connection


def create_employee(name, email, department, salary):

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        query = """
            INSERT INTO employees (name, email, department, salary)
            VALUES (%s, %s, %s, %s)
            RETURNING id, name, email, department, salary, created_at;
        """

        cursor.execute(query, (name, email, department, salary))

        employee = cursor.fetchone()

        connection.commit()

        cursor.close()

        return employee

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def get_all_employees():

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        query = """
            SELECT id, name, email, department, salary, created_at
            FROM employees
            ORDER BY id;
        """

        cursor.execute(query)

        employees = cursor.fetchall()

        cursor.close()

        return employees

    finally:
        connection.close()
def update_employee(employee_id, name, email, department, salary):

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        query = """
            UPDATE employees
            SET name = %s,
                email = %s,
                department = %s,
                salary = %s
            WHERE id = %s
            RETURNING id, name, email, department, salary;
        """

        cursor.execute(
            query,
            (name, email, department, salary, employee_id)
        )

        employee = cursor.fetchone()

        connection.commit()

        cursor.close()

        return employee

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
def delete_employee(employee_id):

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        query = """
            DELETE FROM employees
            WHERE id = %s
            RETURNING id;
        """

        cursor.execute(query, (employee_id,))

        deleted_employee = cursor.fetchone()

        connection.commit()

        cursor.close()

        return deleted_employee

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
def get_employee_by_id(employee_id):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        query = """
            SELECT id, name, email, department, salary, created_at
            FROM employees
            WHERE id = %s;
        """

        cursor.execute(query, (employee_id,))
        employee = cursor.fetchone()

        cursor.close()
        return employee

    finally:
        connection.close()
