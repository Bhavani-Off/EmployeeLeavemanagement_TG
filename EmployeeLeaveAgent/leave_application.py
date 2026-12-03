
from database import save_leave_request
from datetime import datetime, timedelta, date

from leave_tools import get_leave_balance, get_holidays

leave_requests = {}


# --------------------------------
# Calculate working days
# --------------------------------

def calculate_working_days(start_date, end_date):

    total_days = 0

    # Get company holidays
    holiday_result = get_holidays()

    # Extract holiday list from dictionary
    if isinstance(holiday_result, dict):
        holidays = holiday_result.get("holidays", [])
    else:
        holidays = holiday_result

    # Convert holiday values into date objects
    holiday_dates = set()

    for item in holidays:

        if isinstance(item, dict):
            holiday_date = item.get("date")

        elif isinstance(item, str):
            holiday_date = item

        else:
            continue

        if not holiday_date:
            continue

        if isinstance(holiday_date, date):
            holiday_dates.add(holiday_date)
        else:
            holiday_dates.add(
                datetime.strptime(
                    holiday_date, "%Y-%m-%d"
                ).date()
            )

    current_date = start_date

    while current_date <= end_date:

        is_weekday = current_date.weekday() < 5
        is_holiday = current_date in holiday_dates

        if is_weekday and not is_holiday:
            total_days += 1

        current_date += timedelta(days=1)

    return total_days


# --------------------------------
# Start leave application
# --------------------------------

def start_leave_application(user_id):

    leave_requests[user_id] = {
        "step": "leave_type"
    }

    return (
        "Which leave type do you need?\n"
        "1. Annual\n"
        "2. Sick\n"
        "3. Casual"
    )


# --------------------------------
# Process leave application
# --------------------------------

def process_leave_application(user_id, message):

    request = leave_requests.get(user_id)

    if not request:
        return "Please type /apply to start a leave application."

    # STEP 1: Leave Type
    if request["step"] == "leave_type":

        leave_type = message.lower().strip()

        if leave_type not in ["annual", "sick", "casual"]:
            return "Please enter annual, sick, or casual."

        request["leave_type"] = leave_type
        request["step"] = "start_date"

        return "Enter your start date (YYYY-MM-DD)."

    # STEP 2: Start Date
    elif request["step"] == "start_date":

        try:
            start_date = datetime.strptime(
                message.strip(), "%Y-%m-%d"
            ).date()

        except ValueError:
            return "Invalid date. Use YYYY-MM-DD."

        request["start_date"] = start_date
        request["step"] = "end_date"

        return "Enter your end date (YYYY-MM-DD)."

    # STEP 3: End Date
    elif request["step"] == "end_date":

        try:
            end_date = datetime.strptime(
                message.strip(), "%Y-%m-%d"
            ).date()

        except ValueError:
            return "Invalid date. Use YYYY-MM-DD."

        if end_date < request["start_date"]:
            return (
                "End date cannot be before start date.\n"
                "Please enter your end date again (YYYY-MM-DD)."
            )

        try:
            working_days = calculate_working_days(
                request["start_date"],
                end_date
            )

        except Exception as e:
            print("Working day calculation error:", e)
            return (
                "Unable to calculate working days. "
                "Please check the company holiday configuration."
            )

        if working_days == 0:

            request["start_date"] = None
            request["end_date"] = None
            request["working_days"] = 0

            request["step"] = "start_date"

            return (
                "Selected dates contain no working days.\n\n"
                "Let's enter the dates again.\n\n"
                "Please enter your start date (YYYY-MM-DD)."
            )

        request["end_date"] = end_date
        request["working_days"] = working_days
        request["step"] = "reason"

        return (
            f"Requested working days: {working_days}\n"
            "Please enter your leave reason."
        )

    # STEP 4: Leave Reason
    elif request["step"] == "reason":

        reason = message.strip()

        if not reason:
            return "Please enter a valid leave reason."

        request["reason"] = reason

        balances = get_leave_balance("EMP001")

        if not balances.get("success", True):
            return balances.get(
                "message",
                "Unable to retrieve leave balance."
            )

        leave_type = request["leave_type"]

        available_balance = balances.get(
            f"{leave_type}_leave", 0
        )

        requested_days = request["working_days"]

        if requested_days > available_balance:
            return (
                "Insufficient leave balance!\n\n"
                f"Available: {available_balance} days\n"
                f"Requested: {requested_days} days\n\n"
                "Please type /cancel and start a new application."
            )

        request["remaining_balance"] = (
            available_balance - requested_days
        )

        request["step"] = "confirmation"

        return (
            "Please confirm your leave application:\n\n"
            f"Leave Type: {leave_type}\n"
            f"Start Date: {request['start_date']}\n"
            f"End Date: {request['end_date']}\n"
            f"Working Days: {requested_days}\n"
            f"Reason: {reason}\n"
            f"Available Balance: {available_balance}\n"
            f"Remaining Balance: {request['remaining_balance']}\n\n"
            "Type CONFIRM to submit or CANCEL to cancel."
        )

    # STEP 5: Confirmation
    elif request["step"] == "confirmation":

        if message.strip().lower() == "confirm":

            request_id = save_leave_request(
                employee_id="EMP001",
                leave_type=request["leave_type"],
                start_date=request["start_date"],
                end_date=request["end_date"],
                working_days=request["working_days"],
                reason=request["reason"]
            )

            leave_requests.pop(user_id)

            return (
                "Your leave application has been submitted successfully!\n\n"
                f"Application ID: {request_id}\n"
                "Status: Pending Manager Approval"
            )

        if message.strip().lower() == "cancel":

            leave_requests.pop(user_id)

            return "Your leave application has been cancelled."

        return "Please type CONFIRM or CANCEL."

    return "Something went wrong. Type /apply to start again."
