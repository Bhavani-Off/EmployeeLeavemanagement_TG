
import sqlite3

DB_NAME = "employee_leave.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            employee_id TEXT PRIMARY KEY,
            employee_name TEXT,
            annual_leave INTEGER DEFAULT 12,
            sick_leave INTEGER DEFAULT 6,
            casual_leave INTEGER DEFAULT 4,
            telegram_user_id TEXT UNIQUE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leave_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id TEXT,
            leave_type TEXT,
            start_date TEXT,
            end_date TEXT,
            working_days INTEGER,
            reason TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (employee_id)
                REFERENCES employees(employee_id)
        )
    """)

    # Add Telegram column to an existing database if needed
    cursor.execute("PRAGMA table_info(employees)")
    columns = [row[1] for row in cursor.fetchall()]

    if "telegram_user_id" not in columns:
        cursor.execute("""
            ALTER TABLE employees
            ADD COLUMN telegram_user_id TEXT
        """)

    # Add demo employee if not already present
    cursor.execute("""
        INSERT OR IGNORE INTO employees
        (employee_id, employee_name)
        VALUES (?, ?)
    """, ("EMP001", "Demo Employee"))

    conn.commit()
    conn.close()

    print("Database and tables created successfully!")


def register_telegram_user(employee_id, telegram_user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT employee_id
        FROM employees
        WHERE employee_id = ?
    """, (employee_id,))

    employee = cursor.fetchone()

    if not employee:
        conn.close()
        return False

    cursor.execute("""
        UPDATE employees
        SET telegram_user_id = ?
        WHERE employee_id = ?
    """, (str(telegram_user_id), employee_id))

    conn.commit()
    conn.close()

    return True


def get_employee_by_telegram(telegram_user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT employee_id, employee_name
        FROM employees
        WHERE telegram_user_id = ?
    """, (str(telegram_user_id),))

    employee = cursor.fetchone()
    conn.close()

    return employee


def save_leave_request(
    employee_id,
    leave_type,
    start_date,
    end_date,
    working_days,
    reason
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO leave_requests (
            employee_id,
            leave_type,
            start_date,
            end_date,
            working_days,
            reason,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        employee_id,
        leave_type,
        str(start_date),
        str(end_date),
        working_days,
        reason,
        "Pending"
    ))

    conn.commit()
    request_id = cursor.lastrowid
    conn.close()

    return request_id


if __name__ == "__main__":
    create_tables()
