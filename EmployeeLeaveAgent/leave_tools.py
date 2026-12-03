
from datetime import date
from database import get_connection


def get_leave_balance(employee_id: str):
    """Get the employee's available leave balance."""

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT employee_id, employee_name,
       annual_leave, sick_leave, casual_leave
            FROM employees
            WHERE employee_id = ?
            """,
            (employee_id,)
        )

        employee = cursor.fetchone()

        if not employee:
            return {
                "success": False,
                "message": f"Employee {employee_id} not found."
            }

        return {
            "success": True,
            "employee_id": employee[0],
            "employee_name": employee[1],
            "annual_leave": employee[2],
            "sick_leave": employee[3],
            "casual_leave": employee[4]
        }

    finally:
        conn.close()


def get_holidays():
    """Return company holidays."""

    # Replace these sample dates with your actual company holidays.
    holidays = [
        {"date": "2026-01-01", "name": "New Year"},
        {"date": "2026-01-15", "name": "Pongal"},
        {"date": "2026-01-16", "name": "Thiruvalluvar Day"},
        {"date": "2026-01-26", "name": "Republic Day"},
        {"date": "2026-05-01", "name": "May Day"},
        {"date": "2026-08-15", "name": "Independence Day"},
        {"date": "2026-10-02", "name": "Gandhi Jayanti"},
        {"date": "2026-12-25", "name": "Christmas"},
        {"date": "2027-01-01", "name": "New Year"},
        {"date": "2027-01-14", "name": "Pongal"}
    ]

    today = date.today().isoformat()

    upcoming = [
        holiday for holiday in holidays
        if holiday["date"] >= today
    ]

    return {
        "success": True,
        "holidays": upcoming
    }


def get_leave_policy():
    """Return the company leave policy."""

    return {
        "success": True,
        "policies": {
            "Annual Leave": "Employees can use annual leave for personal vacations and planned time off.",
            "Sick Leave": "Employees can use sick leave when they are unwell.",
            "Casual Leave": "Employees can use casual leave for personal or urgent matters.",
            "Application Process": "Submit your leave application through the Employee Leave Assistant.",
            "Approval": "All leave applications are subject to manager approval.",
            "Notice": "Apply in advance whenever possible."
        }
    }
