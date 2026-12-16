from db import get_db_connection


def create_tables():
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(150) UNIQUE NOT NULL,
                department VARCHAR(100) NOT NULL,
                salary NUMERIC(10, 2) CHECK (salary >= 0),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        connection.commit()

        print("Employee table created successfully")

        cursor.close()

    finally:
        connection.close()


if __name__ == "__main__":
    create_tables()
