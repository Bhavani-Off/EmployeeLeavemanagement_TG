
import os
import json
import traceback
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

from leave_tools import (
    get_leave_balance,
    get_holidays,
    get_leave_policy
)


# --------------------------------
# 1. Load environment configuration
# --------------------------------

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE, override=True)

API_KEY = os.getenv("GROQ_API_KEY", "").strip()
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

EMPLOYEE_ID = "EMP001"

if not API_KEY:
    raise ValueError(
        f"GROQ_API_KEY not found. Check: {ENV_FILE}"
    )

print("Environment file:", ENV_FILE)
print("Groq API key loaded:", bool(API_KEY))
print("Groq API key prefix:", API_KEY[:4])

client = Groq(api_key=API_KEY)


# --------------------------------
# 2. Define AI tools
# --------------------------------

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_leave_balance",
            "description": "Get employee annual, sick and casual leave balance.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_holidays",
            "description": "Get upcoming company holidays.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_leave_policy",
            "description": "Get company leave policies.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]


# --------------------------------
# 3. Execute tools
# --------------------------------

def execute_tool(function_name, arguments):

    if function_name == "get_leave_balance":
        return get_leave_balance(EMPLOYEE_ID)

    elif function_name == "get_holidays":
        return get_holidays()

    elif function_name == "get_leave_policy":
        return get_leave_policy()

    return {
        "success": False,
        "message": "Unknown tool requested."
    }


# --------------------------------
# 4. AI Agent
# --------------------------------

def ask_agent(question):

    messages = [
        {
            "role": "system",
            "content": """
You are an Employee Leave Assistant.

You can answer questions about:
- Employee leave balance
- Company holidays
- Leave policies
- Leave applications

Instructions:
1. For leave balance, call get_leave_balance.
2. For company holidays, call get_holidays.
3. For leave policies, call get_leave_policy.
4. Always use actual tool results.
5. Never invent leave balances or holiday details.
6. Give answers in simple English.
7. If a tool reports an error, explain it clearly.
"""
        },
        {
            "role": "user",
            "content": question
        }
    ]

    try:

        for attempt in range(5):

            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                temperature=0.2
            )

            assistant_message = response.choices[0].message

            if not assistant_message.tool_calls:

                return (
                    assistant_message.content
                    or "Please try asking your leave-related question again."
                )

            # Add assistant tool calls to conversation
            messages.append({
                "role": "assistant",
                "content": assistant_message.content or "",
                "tool_calls": [
                    {
                        "id": tool_call.id,
                        "type": "function",
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments
                        }
                    }
                    for tool_call in assistant_message.tool_calls
                ]
            })

            # Execute requested tools
            for tool_call in assistant_message.tool_calls:

                function_name = tool_call.function.name

                arguments = json.loads(
                    tool_call.function.arguments or "{}"
                )

                print("Calling tool:", function_name)

                result = execute_tool(
                    function_name,
                    arguments
                )

                print("Tool result:", result)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result)
                })

        return "Unable to complete the request. Please try again."

    except Exception as e:

        print("\n========== AI AGENT ERROR ==========")
        traceback.print_exc()
        print("====================================\n")

        return (
            f"Unable to process your request. "
            f"Error: {type(e).__name__}: {str(e)}"
        )


# --------------------------------
# 5. Test agent directly
# --------------------------------

if __name__ == "__main__":

    print("\nEmployee Leave AI Agent Started!")
    print("Model:", MODEL)

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit"]:
            print("Agent stopped.")
            break

        if not question:
            continue

        answer = ask_agent(question)

        print("\nAssistant:", answer)
