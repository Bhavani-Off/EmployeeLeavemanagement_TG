
const API_URL = "http://127.0.0.1:8000";

export const api = {
  async getBalance(employeeId: string) {
    const response = await fetch(
      `${API_URL}/api/employees/${employeeId}/balance`
    );

    if (!response.ok) {
      throw new Error("Unable to fetch leave balance");
    }

    return response.json();
  },

  async getHistory(employeeId: string) {
    const response = await fetch(
      `${API_URL}/api/employees/${employeeId}/requests`
    );

    if (!response.ok) {
      throw new Error("Unable to fetch leave history");
    }

    return response.json();
  },

  async applyLeave(data: {
    employee_id: string;
    leave_type: string;
    start_date: string;
    end_date: string;
    reason: string;
  }) {
    const response = await fetch(
      `${API_URL}/api/leave-requests`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(data),
      }
    );

    const result = await response.json();

    if (!response.ok) {
      throw new Error(result.detail || "Leave application failed");
    }

    return result;
  },

   // Chat API
  async chat(message: string) {
    const response = await fetch(`${API_URL}/api/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        employee_id: "EMP001",
        message: message,
      }),
    });

    const result = await response.json();

    if (!response.ok) {
      throw new Error(result.detail || "Unable to contact assistant");
    }

    return result as {
      success: boolean;
      reply: string;
    };
  },
};
