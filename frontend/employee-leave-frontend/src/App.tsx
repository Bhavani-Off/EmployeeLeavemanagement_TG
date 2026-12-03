
import { useEffect, useState } from "react";

import Dashboard from "./components/Dashboard";
import ApplyLeave from "./components/ApplyLeave";
import LeaveHistory from "./components/LeaveHistory";
import ChatAssistant from "./components/ChatAssistant";

import { api } from "./services/api";

type Page = "dashboard" | "apply" | "history" | "assistant";

function App() {
  const [page, setPage] = useState<Page>("dashboard");
  const [balance, setBalance] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);

  const employeeId = "EMP001";

  const loadData = async () => {
    try {
      const [balanceData, historyData] = await Promise.all([
        api.getBalance(employeeId),
        api.getHistory(employeeId),
      ]);

      setBalance(balanceData);
      setHistory(
        Array.isArray(historyData)
          ? historyData
          : historyData.requests ?? []
      );
    } catch (error) {
      console.error("Unable to load employee data:", error);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const menuItems: { id: Page; label: string }[] = [
    { id: "dashboard", label: "Dashboard" },
    { id: "apply", label: "Apply Leave" },
    { id: "history", label: "Leave History" },
    
  ];

  return (
    <div className="min-h-screen bg-gray-100 flex">
      <aside className="w-64 bg-slate-900 text-white p-5">
        <h1 className="text-xl font-bold mb-8">
          Employee Portal
        </h1>

        <nav className="space-y-3">
          {menuItems.map((item) => (
            <button
              key={item.id}
              onClick={() => setPage(item.id)}
              className={`w-full text-left p-3 rounded-lg ${
                page === item.id
                  ? "bg-blue-600"
                  : "hover:bg-slate-700"
              }`}
            >
              {item.label}
            </button>
          ))}
        </nav>
      </aside>

      <main className="flex-1 p-6 md:p-10 overflow-x-hidden">
        {page === "dashboard" && (
          <Dashboard />
        )}

        {page === "apply" && (
          <ApplyLeave onSuccess={loadData} />
        )}

        {page === "history" && (
          <LeaveHistory history={history} />
        )}

        {page === "assistant" && (
          <div className="max-w-3xl">
            <ChatAssistant />
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
