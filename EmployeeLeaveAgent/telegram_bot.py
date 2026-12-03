
import asyncio
import logging
import os
from pathlib import Path

from dotenv import load_dotenv

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

from agent import ask_agent

from leave_tools import (
    get_leave_balance,
    get_holidays,
    get_leave_policy
)

from leave_application import (
    leave_requests,
    start_leave_application,
    process_leave_application
)


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()

EMPLOYEE_ID = "EMP001"

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# START COMMAND
# --------------------------------------------------

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    welcome_message = """
Welcome to Employee Leave Assistant! 👋

I can help you with:

1. Leave balance
2. Company holidays
3. Leave policies
4. Apply for leave

You can ask questions naturally.

Examples:

• How many leaves do I have?
• Show company holidays.
• What is the sick leave policy?
• I want to apply for leave.

Commands:

/start - Start the assistant
/apply - Apply for leave
/cancel - Cancel current application
/balance - Check leave balance
/holidays - View holidays
/policy - View leave policies
"""

    await update.message.reply_text(welcome_message)


# --------------------------------------------------
# LEAVE BALANCE
# --------------------------------------------------

async def show_leave_balance(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE = None
):

    result = await asyncio.to_thread(
        get_leave_balance,
        EMPLOYEE_ID
    )

    if not result.get("success"):
        await update.message.reply_text(
            result.get("message", "Unable to get leave balance.")
        )
        return

    message = f"""
Your Leave Balance

Employee: {result['employee_name']}
Employee ID: {result['employee_id']}

Annual Leave: {result['annual_leave']} days
Sick Leave: {result['sick_leave']} days
Casual Leave: {result['casual_leave']} days
"""

    await update.message.reply_text(message)


# --------------------------------------------------
# COMPANY HOLIDAYS
# --------------------------------------------------

async def show_holidays(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE = None
):

    result = await asyncio.to_thread(get_holidays)

    if not result.get("success"):
        await update.message.reply_text(
            "Unable to retrieve company holidays."
        )
        return

    holidays = result.get("holidays", [])

    if not holidays:
        await update.message.reply_text(
            "There are no upcoming holidays in the configured list."
        )
        return

    message = "Company Holidays 🎉\n\n"

    for holiday in holidays:
        message += (
            f"📅 {holiday['date']} - {holiday['name']}\n"
        )

    await update.message.reply_text(message)


# --------------------------------------------------
# LEAVE POLICY
# --------------------------------------------------

async def show_leave_policy(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE = None
):

    result = await asyncio.to_thread(get_leave_policy)

    if not result.get("success"):
        await update.message.reply_text(
            "Unable to retrieve leave policies."
        )
        return

    policies = result.get("policies", {})

    message = "Company Leave Policies 📋\n\n"

    for title, description in policies.items():
        message += f"🔹 {title}\n{description}\n\n"

    await update.message.reply_text(message)


# --------------------------------------------------
# APPLY LEAVE
# --------------------------------------------------

async def apply_leave(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user_id = update.effective_user.id

    response = await asyncio.to_thread(
        start_leave_application,
        user_id
    )

    await update.message.reply_text(str(response))


# --------------------------------------------------
# CANCEL LEAVE
# --------------------------------------------------

async def cancel_leave(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user_id = update.effective_user.id

    if user_id in leave_requests:

        leave_requests.pop(user_id, None)

        await update.message.reply_text(
            "Your leave application process has been cancelled. "
            "You can start again anytime using /apply."
        )

    else:

        await update.message.reply_text(
            "You don't have an active leave application."
        )


# --------------------------------------------------
# NATURAL LANGUAGE MESSAGE HANDLER
# --------------------------------------------------

async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user_id = update.effective_user.id

    user_message = update.message.text.strip()
    message = user_message.lower()

    logger.info("User message: %s", user_message)

    # 1. HANDLE CANCELLATION FIRST

    cancel_keywords = [
        "cancel",
        "stop",
        "exit"
    ]

    if message in cancel_keywords:

        if user_id in leave_requests:

            leave_requests.pop(user_id, None)

            await update.message.reply_text(
                "Your leave application process has been cancelled. "
                "You can start again anytime using /apply."
            )

        else:

            await update.message.reply_text(
                "You don't have an active leave application."
            )

        return

    # 2. CONTINUE EXISTING LEAVE APPLICATION

    if user_id in leave_requests:

        response = await asyncio.to_thread(
            process_leave_application,
            user_id,
            user_message
        )

        await update.message.reply_text(str(response))
        return

    # 3. LEAVE BALANCE QUESTIONS

    balance_keywords = [
        "leave balance",
        "remaining leave",
        "available leave",
        "how many leaves",
        "how much leave",
        "annual leave balance",
        "sick leave balance",
        "casual leave balance"
    ]

    if any(keyword in message for keyword in balance_keywords):

        await show_leave_balance(update)
        return

    # 4. HOLIDAY QUESTIONS

    holiday_keywords = [
        "holiday",
        "holidays",
        "company holiday",
        "public holiday",
        "next holiday"
    ]

    if any(keyword in message for keyword in holiday_keywords):

        await show_holidays(update)
        return

    # 5. LEAVE POLICY QUESTIONS

    policy_keywords = [
        "policy",
        "policies",
        "leave rules",
        "leave process",
        "approval process",
        "sick leave allowed",
        "annual leave allowed",
        "casual leave allowed"
    ]

    if any(keyword in message for keyword in policy_keywords):

        await show_leave_policy(update)
        return

    # 6. APPLY FOR LEAVE QUESTIONS

    apply_keywords = [
        "apply for leave",
        "apply leave",
        "need leave",
        "want leave",
        "take leave",
        "request leave",
        "book leave"
    ]

    if any(keyword in message for keyword in apply_keywords):

        await apply_leave(update, context)
        return

    # 7. AI FALLBACK FOR GENERAL QUESTIONS

    try:

        response = await asyncio.to_thread(
            ask_agent,
            user_message
        )

        await update.message.reply_text(str(response))

    except Exception as error:

        logger.exception("AI error")

        await update.message.reply_text(
            f"Unable to process your request: {error}"
        )


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    if not TELEGRAM_BOT_TOKEN:

        raise ValueError(
            "TELEGRAM_BOT_TOKEN is missing from your .env file."
        )

    app = (
        Application.builder()
        .token(TELEGRAM_BOT_TOKEN)
        .build()
    )

    # COMMAND HANDLERS

    app.add_handler(
        CommandHandler("start", start)
    )

    app.add_handler(
        CommandHandler("apply", apply_leave)
    )

    app.add_handler(
        CommandHandler("cancel", cancel_leave)
    )

    app.add_handler(
        CommandHandler("balance", show_leave_balance)
    )

    app.add_handler(
        CommandHandler("holidays", show_holidays)
    )

    app.add_handler(
        CommandHandler("policy", show_leave_policy)
    )

    # NORMAL TEXT MESSAGE HANDLER

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    print("Employee Leave Telegram Bot started!")

    app.run_polling()


if __name__ == "__main__":
    main()
