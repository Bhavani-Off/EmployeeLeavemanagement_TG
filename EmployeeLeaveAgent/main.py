
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timedelta
from api import router as chat_router
from database import get_connection, create_tables
from leave_tools import get_holidays

app = FastAPI(title="Employee Leave Management API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class LeaveApplication(BaseModel):
    employee_id: str
    leave_type: str
    start_date: str
    end_date: str
    reason: str




app.include_router(chat_router)

def calculate_working_days(start_date, end_date):
    holiday_result = get_holidays()

    holidays = {
        item["date"]
        for item in holiday_result.get("holidays", [])
    }

    try:
        start = datetime.strptime(
            start_date, "%Y-%m-%d"
        ).date()

        end = datetime.strptime(
            end_date, "%Y-%m-%d"
        ).date()

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid date format. Use YYYY-MM-DD."
        )

    if end < start:
        raise HTTPException(
            status_code=400,
            detail="End date must be after start date"
        )

    total_days = 0
    current = start

    while current <= end:
        if (
            current.weekday() < 5
            and current.isoformat() not in holidays
        ):
            total_days += 1

        current += timedelta(days=1)

    if total_days == 0:
        raise HTTPException(
            status_code=400,
            detail="No working days found in selected dates"
        )

    return total_days


@app.on_event("startup")
def startup():
    create_tables()


@app.get("/")
def home():
    return {"message": "Employee Leave API is running"}


# GET Employee Leave Balance
@app.get("/api/employees/{employee_id}/balance")
def get_balance(employee_id: str):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT employee_id, employee_name,
                   annual_leave, sick_leave, casual_leave
            FROM employees
            WHERE employee_id = ?
        """, (employee_id,))

        employee = cursor.fetchone()

        if not employee:
            raise HTTPException(
                status_code=404,
                detail="Employee not found"
            )

        return {
            "employee_id": employee[0],
            "employee_name": employee[1],
            "annual_leave": employee[2],
            "sick_leave": employee[3],
            "casual_leave": employee[4]
        }

    finally:
        conn.close()


# GET Employee Leave History
@app.get("/api/employees/{employee_id}/requests")
def get_leave_requests(employee_id: str):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT id, leave_type, start_date, end_date,
                   working_days, reason, status
            FROM leave_requests
            WHERE employee_id = ?
            ORDER BY id DESC
        """, (employee_id,))

        rows = cursor.fetchall()

        return [
            {
                "id": row[0],
                "leave_type": row[1],
                "start_date": row[2],
                "end_date": row[3],
                "working_days": row[4],
                "reason": row[5],
                "status": row[6]
            }
            for row in rows
        ]

    finally:
        conn.close()


# POST Apply Leave
@app.post("/api/leave-requests")
def apply_leave(data: LeaveApplication):

    allowed_types = ["annual", "sick", "casual"]

    if data.leave_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Invalid leave type"
        )

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT annual_leave, sick_leave, casual_leave
            FROM employees
            WHERE employee_id = ?
        """, (data.employee_id,))

        balance = cursor.fetchone()

        if not balance:
            raise HTTPException(
                status_code=404,
                detail="Employee not found"
            )

        working_days = calculate_working_days(
            data.start_date,
            data.end_date
        )

        available = {
            "annual": balance[0],
            "sick": balance[1],
            "casual": balance[2]
        }[data.leave_type]

        if working_days > available:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient leave balance. Available: {available}"
            )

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
            VALUES (?, ?, ?, ?, ?, ?, 'Pending')
        """, (
            data.employee_id,
            data.leave_type,
            data.start_date,
            data.end_date,
            working_days,
            data.reason
        ))

        request_id = cursor.lastrowid
        conn.commit()

        return {
            "message": "Leave application submitted successfully",
            "application_id": request_id,
            "working_days": working_days,
            "status": "Pending"
        }

    except HTTPException:
        conn.rollback()
        raise

    except Exception as error:
        conn.rollback()
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    finally:
        conn.close()
