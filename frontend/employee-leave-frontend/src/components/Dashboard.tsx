
import { useEffect, useState } from "react";
import { api } from "../services/api";

type Balance = {
  employee_id: string;
  employee_name: string;
  annual_leave: number;
  sick_leave: number;
  casual_leave: number;
};

type LeaveRequest = {
  id: number;
  leave_type: string;
  start_date: string;
  end_date: string;
  working_days: number;
  reason: string;
  status: string;
};

function Dashboard() {
  const [balance, setBalance] = useState<Balance | null>(null);
  const [requests, setRequests] = useState<LeaveRequest[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState("");

  const employeeId = "EMP001";

  const loadDashboard = async (isRefresh = false) => {
    try {
      if (isRefresh) {
        setRefreshing(true);
      } else {
        setLoading(true);
      }

      setError("");

      const [balanceData, historyData] = await Promise.all([
        api.getBalance(employeeId),
        api.getHistory(employeeId),
      ]);

      setBalance(balanceData);
      setRequests(Array.isArray(historyData) ? historyData : []);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load dashboard"
      );
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  const pendingRequests = requests.filter(
    (item) => item.status?.toLowerCase() === "pending"
  );

  const cards = [
    {
      title: "Annual Leave",
      value: balance?.annual_leave ?? 0,
      total: 12,
      icon: "🌴",
      gradient: "from-blue-500 to-indigo-600",
      light: "bg-blue-50",
      text: "text-blue-700",
      bar: "bg-blue-500",
    },
    {
      title: "Sick Leave",
      value: balance?.sick_leave ?? 0,
      total: 6,
      icon: "🩺",
      gradient: "from-emerald-500 to-green-600",
      light: "bg-emerald-50",
      text: "text-emerald-700",
      bar: "bg-emerald-500",
    },
    {
      title: "Casual Leave",
      value: balance?.casual_leave ?? 0,
      total: 4,
      icon: "☕",
      gradient: "from-orange-400 to-amber-500",
      light: "bg-orange-50",
      text: "text-orange-700",
      bar: "bg-orange-500",
    },
  ];

  if (loading) {
    return (
      <div className="flex min-h-[60vh] flex-col items-center justify-center gap-4">
        <div className="h-12 w-12 animate-spin rounded-full border-4 border-blue-100 border-t-blue-600" />
        <p className="animate-pulse text-sm font-medium text-gray-500">
          Loading your dashboard...
        </p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex min-h-[40vh] flex-col items-center justify-center rounded-2xl bg-white p-8 shadow-sm">
        <span className="text-5xl">⚠️</span>
        <p className="mt-4 font-semibold text-red-600">{error}</p>

        <button
          onClick={() => loadDashboard()}
          className="mt-5 rounded-xl bg-blue-600 px-6 py-3 text-sm font-semibold text-white transition-all hover:-translate-y-1 hover:bg-blue-700"
        >
          Try Again
        </button>
      </div>
    );
  }

  return (
    <div className="min-h-screen space-y-7 bg-gradient-to-br from-slate-50 via-blue-50/30 to-indigo-50/40 p-4 md:p-7">

      {/* Welcome Header */}

      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-r from-blue-700 via-indigo-600 to-violet-600 p-6 text-white shadow-xl shadow-blue-200/50 md:p-8 animate-[fadeIn_0.5s_ease-out]">

        <div className="absolute -right-10 -top-20 h-56 w-56 rounded-full bg-white/10 blur-3xl" />
        <div className="absolute -bottom-20 right-1/3 h-40 w-40 rounded-full bg-blue-300/20 blur-3xl" />

        <div className="relative z-10 flex flex-col justify-between gap-5 sm:flex-row sm:items-center">

          <div>
            <p className="text-sm font-medium text-blue-100">
              Employee Leave Management
            </p>

            <h1 className="mt-2 text-2xl font-bold md:text-3xl">
              Welcome back, {balance?.employee_name || "Employee"}!
            </h1>

            <p className="mt-2 text-sm text-blue-100">
              Here's your leave overview and application status.
            </p>

            <div className="mt-5 inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2 text-xs backdrop-blur-md">
              <span className="h-2 w-2 rounded-full bg-green-300" />
              Employee ID: {balance?.employee_id}
            </div>
          </div>

          <div className="flex h-20 w-20 items-center justify-center self-start rounded-2xl border border-white/20 bg-white/10 text-4xl shadow-lg backdrop-blur-md transition-transform duration-500 hover:rotate-12 hover:scale-110 sm:self-center">
            👋
          </div>

        </div>
      </div>

      {/* Summary Cards */}

      <div>
        <div className="mb-5 flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold text-gray-800">
              Leave Balance
            </h2>
            <p className="mt-1 text-sm text-gray-500">
              Your available leave days
            </p>
          </div>

          <span className="rounded-full bg-blue-100 px-3 py-1.5 text-xs font-semibold text-blue-700">
            2026
          </span>
        </div>

        <div className="grid grid-cols-1 gap-5 md:grid-cols-3">

          {cards.map((card, index) => {
            const percentage =
              card.total > 0
                ? Math.min((card.value / card.total) * 100, 100)
                : 0;

            return (
              <div
                key={card.title}
                style={{ animationDelay: `${index * 120}ms` }}
                className="group rounded-2xl border border-white bg-white p-6 shadow-sm transition-all duration-300 hover:-translate-y-2 hover:shadow-xl hover:shadow-blue-100/60 animate-[fadeIn_0.6s_ease-out_both]"
              >
                <div className="flex items-center justify-between">
                  <div className={`flex h-12 w-12 items-center justify-center rounded-xl ${card.light} text-2xl transition-transform duration-300 group-hover:rotate-12 group-hover:scale-110`}>
                    {card.icon}
                  </div>

                  <span className={`rounded-full px-3 py-1 text-xs font-semibold ${card.light} ${card.text}`}>
                    Available
                  </span>
                </div>

                <p className="mt-5 text-sm font-medium text-gray-500">
                  {card.title}
                </p>

                <div className="mt-2 flex items-end gap-2">
                  <span className="text-4xl font-extrabold tracking-tight text-gray-800">
                    {card.value}
                  </span>
                  <span className="mb-1 text-sm text-gray-400">
                    / {card.total} days
                  </span>
                </div>

                <div className="mt-5 h-2 overflow-hidden rounded-full bg-gray-100">
                  <div
                    className={`h-full rounded-full ${card.bar} transition-all duration-1000 ease-out`}
                    style={{ width: `${percentage}%` }}
                  />
                </div>

                <p className="mt-2 text-xs text-gray-400">
                  {Math.round(percentage)}% remaining
                </p>
              </div>
            );
          })}

        </div>
      </div>

      {/* Pending Requests */}

      <div className="overflow-hidden rounded-2xl border border-white bg-white shadow-sm transition-shadow duration-300 hover:shadow-lg animate-[fadeIn_0.8s_ease-out]">

        <div className="flex flex-col justify-between gap-3 border-b border-gray-100 p-5 sm:flex-row sm:items-center md:p-6">

          <div>
            <h2 className="text-xl font-bold text-gray-800">
              Pending Leave Requests
            </h2>

            <p className="mt-1 text-sm text-gray-500">
              Track your submitted leave applications
            </p>
          </div>

          <div className="flex items-center gap-3">

            <span className="rounded-full border border-amber-200 bg-amber-50 px-4 py-2 text-xs font-bold text-amber-700">
              {pendingRequests.length} Pending
            </span>

            <button
              onClick={() => loadDashboard(true)}
              disabled={refreshing}
              title="Refresh dashboard"
              className="flex h-10 w-10 items-center justify-center rounded-xl border border-gray-200 bg-gray-50 text-gray-600 transition-all duration-300 hover:rotate-180 hover:border-blue-300 hover:bg-blue-50 hover:text-blue-600 disabled:opacity-50"
            >
              <span className={refreshing ? "animate-spin" : ""}>
                ↻
              </span>
            </button>

          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full min-w-[850px] text-left">

            <thead>
              <tr className="bg-slate-50 text-xs uppercase tracking-wider text-gray-500">
                <th className="px-5 py-4 font-semibold">Request ID</th>
                <th className="px-5 py-4 font-semibold">Leave Type</th>
                <th className="px-5 py-4 font-semibold">Start Date</th>
                <th className="px-5 py-4 font-semibold">End Date</th>
                <th className="px-5 py-4 font-semibold">Days</th>
                <th className="px-5 py-4 font-semibold">Reason</th>
                <th className="px-5 py-4 font-semibold">Status</th>
              </tr>
            </thead>

            <tbody>
              {pendingRequests.length > 0 ? (
                pendingRequests.map((item, index) => (
                  <tr
                    key={item.id}
                    style={{ animationDelay: `${index * 80}ms` }}
                    className="border-b border-gray-100 transition-colors duration-200 hover:bg-blue-50/60 animate-[fadeIn_0.4s_ease-out_both]"
                  >
                    <td className="px-5 py-4 text-sm font-bold text-blue-600">
                      #{item.id}
                    </td>

                    <td className="px-5 py-4">
                      <span className="rounded-lg bg-indigo-50 px-3 py-1.5 text-xs font-semibold capitalize text-indigo-700">
                        {item.leave_type}
                      </span>
                    </td>

                    <td className="px-5 py-4 text-sm text-gray-600">
                      {item.start_date}
                    </td>

                    <td className="px-5 py-4 text-sm text-gray-600">
                      {item.end_date}
                    </td>

                    <td className="px-5 py-4 text-sm font-semibold text-gray-700">
                      {item.working_days}
                    </td>

                    <td className="max-w-[180px] truncate px-5 py-4 text-sm text-gray-500" title={item.reason}>
                      {item.reason}
                    </td>

                    <td className="px-5 py-4">
                      <span className="inline-flex items-center gap-2 rounded-full border border-amber-200 bg-amber-50 px-3 py-1.5 text-xs font-bold text-amber-700">
                        <span className="h-2 w-2 animate-pulse rounded-full bg-amber-500" />
                        {item.status}
                      </span>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={7} className="px-5 py-14 text-center">
                    <div className="animate-[fadeIn_0.5s_ease-out]">
                      <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl bg-blue-50 text-3xl">
                        📋
                      </div>

                      <h3 className="mt-4 font-bold text-gray-700">
                        No Pending Requests
                      </h3>

                      <p className="mt-2 text-sm text-gray-400">
                        You don't have any leave requests waiting for approval.
                      </p>
                    </div>
                  </td>
                </tr>
              )}
            </tbody>

          </table>
        </div>

        <div className="flex items-center justify-between border-t border-gray-100 bg-slate-50/70 px-5 py-4">
          <p className="text-xs text-gray-400">
            Showing {pendingRequests.length} pending requests
          </p>

          <button
            onClick={() => loadDashboard(true)}
            disabled={refreshing}
            className="text-xs font-semibold text-blue-600 transition-colors hover:text-blue-800 disabled:opacity-50"
          >
            {refreshing ? "Refreshing..." : "Refresh Data →"}
          </button>
        </div>

      </div>

      <style>{`
        @keyframes fadeIn {
          from {
            opacity: 0;
            transform: translateY(18px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }
      `}</style>

    </div>
  );
}

export default Dashboard;
