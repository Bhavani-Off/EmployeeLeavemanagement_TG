
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timedelta

from database import get_connection, create_tables
from leave_tools import get_holidays

from fastapi import APIRouter
from database import get_connection


router = APIRouter()

app = FastAPI(title="Employee Leave Management API")

# Allow React frontend to access Python APIs
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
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


def calculate_working_days(start_date, end_date):
    holidays = {
        item["date"] for item in get_holidays()
    }

    start = datetime.strptime(start_date, "%Y-%m-%d").date()
    end = datetime.strptime(end_date, "%Y-%m-%d").date()

    if end < start:
        raise HTTPException(
            status_code=400,
            detail="End date must be after start date"
        )

    total_days = 0
    current = start

    while current <= end:
        if current.weekday() < 5 and current.isoformat() not in holidays:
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


# Get employee leave balance
@app.get("/api/employees/{employee_id}/balance")
def get_balance(employee_id: str):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT employee_id, employee_name,
               annual_leave, sick_leave, casual_leave
        FROM employees
        WHERE employee_id = ?
    """, (employee_id,))

    employee = cursor.fetchone()
    conn.close()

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


# Get employee leave history
@app.get("/api/employees/{employee_id}/requests")
def get_leave_requests(employee_id: str):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, leave_type, start_date, end_date,
               working_days, reason, status
        FROM leave_requests
        WHERE employee_id = ?
        ORDER BY id DESC
    """, (employee_id,))

    rows = cursor.fetchall()
    conn.close()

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


# Apply for leave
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

        balance_column = {
            "annual": balance[0],
            "sick": balance[1],
            "casual": balance[2]
        }

        available = balance_column[data.leave_type]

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

    except Exception:
        conn.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to submit leave application"
        )

    finally:
        conn.close()



from fastapi import APIRouter
from pydantic import BaseModel

from database import get_connection
from leave_tools import get_holidays

router = APIRouter()


class ChatMessage(BaseModel):
    employee_id: str = "EMP001"
    message: str


@router.post("/api/chat")
def chat(data: ChatMessage):

    message = data.message.strip().lower()
    employee_id = data.employee_id

    # Greeting
    if message in ["hi", "hello", "hey", "good morning", "good evening"]:
        return {
            "success": True,
            "reply": (
                "Hello! Welcome to Employee Leave Assistant. "
                "You can ask about leave balance, leave history, "
                "holidays, policies, or applying for leave."
            )
        }

    # Leave balance
    if any(phrase in message for phrase in [
    "balance",
    "remaining leave",
    "total leave",
    "total sick leave",
    "sick leave",
    "annual leave",
    "casual leave",
    "how many leaves",
    "how many sick days"
]):
        
    

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT employee_name, annual_leave,
                       sick_leave, casual_leave
                FROM employees
                WHERE employee_id = ?
            """, (employee_id,))

            employee = cursor.fetchone()

            if not employee:
                return {
                    "success": False,
                    "reply": "Employee not found."
                }

            return {
    "success": True,
    "reply": (
        "📊 YOUR LEAVE BALANCE\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        f"👤 Employee: {employee[0]}\n\n"
        f"🟢 Annual Leave: {employee[1]} days\n"
        f"🔵 Sick Leave: {employee[2]} days\n"
        f"🟣 Casual Leave: {employee[3]} days\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "✅ These are your available leave balances."
    )
}

        finally:
            conn.close()

  
    # Pending leave
    if "pending" in message:

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT id, leave_type, start_date, end_date,
                       working_days, status
                FROM leave_requests
                WHERE employee_id = ?
                AND LOWER(status) = 'pending'
                ORDER BY id DESC
            """, (employee_id,))

            rows = cursor.fetchall()

            if not rows:
                reply = "You do not have any pending leave applications."

            else:
                reply = (
                    f"📋 Your Pending Leave Applications\n"
                    f"Total Pending Applications: {len(rows)}\n"
                    f"{'─' * 35}\n"
                )

                for index, row in enumerate(rows, start=1):
                    reply += (
                        f"\n🔹 Application {index}\n"
                        f"🆔 Application ID: {row[0]}\n"
                        f"📌 Leave Type: {row[1].capitalize()}\n"
                        f"📅 From: {row[2]}\n"
                        f"📅 To: {row[3]}\n"
                        f"⏳ Working Days: {row[4]}\n"
                        f"🔄 Status: {row[5]}\n"
                        f"{'─' * 35}\n"
                    )

            return {
                "success": True,
                "reply": reply
            }

        finally:
            conn.close()

    # Leave history
    if any(word in message for word in ["history", "status", "applications"]):

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT leave_type, start_date, end_date,
                       working_days, status
                FROM leave_requests
                WHERE employee_id = ?
                ORDER BY id DESC
            """, (employee_id,))

            rows = cursor.fetchall()

            if not rows:
                reply = "You have not submitted any leave applications."
            else:
                reply = "Your leave application history:\n"

                for row in rows:
                    reply += (
                        f"\nType: {row[0]}"
                        f"\nFrom: {row[1]}"
                        f"\nTo: {row[2]}"
                        f"\nDays: {row[3]}"
                        f"\nStatus: {row[4]}\n"
                    )

            return {
                "success": True,
                "reply": reply
            }

        finally:
            conn.close()

    # Company holidays
    if "holiday" in message:

        result = get_holidays()

        if isinstance(result, dict):
            holidays = result.get("holidays", [])
        else:
            holidays = result

        if not holidays:
            reply = "No company holiday information is available."
        else:
            reply = "Upcoming company holidays:\n"

            for holiday in holidays:
                reply += (
                    f"\n{holiday.get('date', 'Date unavailable')} - "
                    f"{holiday.get('name', 'Holiday')}"
                )

        return {
            "success": True,
            "reply": reply
        }

    # Leave policy
    if "policy" in message:
        return {
            "success": True,
            "reply": (
                "Leave Policy:\n"
                "1. Annual Leave\n"
                "2. Sick Leave\n"
                "3. Casual Leave\n"
                "Please check your available balance before applying."
            )
        }

    # Apply leave
    if "apply" in message or "leave application" in message:
        return {
            "success": True,
            "reply": (
                "To apply for leave, please open the Apply Leave "
                "page in your application and submit your leave details."
            )
        }

    # Cancel conversation
    if message in ["cancel", "stop", "exit"]:
        return {
            "success": True,
            "reply": "Chat conversation cancelled. You can message me again anytime."
        }

    # Default response
    return {
        "success": True,
        "reply": (
            "Sorry, I didn't understand your request. "
            "You can ask me about leave balance, pending applications, "
            "leave history, company holidays, or leave policy."
        )
    }
