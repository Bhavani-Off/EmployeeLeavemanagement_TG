
type LeaveRequest = {
  id?: number;
  application_id?: number;
  leave_type: string;
  start_date: string;
  end_date: string;
  working_days?: number;
  reason: string;
  status: string;
};

type Props = {
  history: LeaveRequest[];
};

function LeaveHistory({ history }: Props) {
  const getStatusStyle = (status: string) => {
    switch (status?.toLowerCase()) {
      case "approved":
        return "bg-green-50 text-green-700 border-green-200";

      case "rejected":
        return "bg-red-50 text-red-700 border-red-200";

      case "pending":
        return "bg-amber-50 text-amber-700 border-amber-200";

      default:
        return "bg-gray-50 text-gray-600 border-gray-200";
    }
  };

  const getLeaveIcon = (type: string) => {
    switch (type?.toLowerCase()) {
      case "annual":
        return "🌴";
      case "sick":
        return "🩺";
      case "casual":
        return "☕";
      default:
        return "📅";
    }
  };

  const approvedCount = history.filter(
    (item) => item.status?.toLowerCase() === "approved"
  ).length;

  const pendingCount = history.filter(
    (item) => item.status?.toLowerCase() === "pending"
  ).length;

  const rejectedCount = history.filter(
    (item) => item.status?.toLowerCase() === "rejected"
  ).length;

  const summaryCards = [
    {
      title: "Total Requests",
      value: history.length,
      icon: "📋",
      color: "bg-blue-50 text-blue-700",
    },
    {
      title: "Approved",
      value: approvedCount,
      icon: "✓",
      color: "bg-green-50 text-green-700",
    },
    {
      title: "Pending",
      value: pendingCount,
      icon: "⏳",
      color: "bg-amber-50 text-amber-700",
    },
    {
      title: "Rejected",
      value: rejectedCount,
      icon: "✕",
      color: "bg-red-50 text-red-700",
    },
  ];

  return (
    <div className="min-h-screen space-y-7 bg-gradient-to-br from-slate-50 via-blue-50/30 to-indigo-50/40 p-4 md:p-7">

      {/* Header */}

      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-r from-blue-700 via-indigo-600 to-violet-600 p-6 text-white shadow-xl shadow-blue-200/50 md:p-8 animate-[fadeIn_0.5s_ease-out]">

        <div className="absolute -right-10 -top-20 h-56 w-56 rounded-full bg-white/10 blur-3xl" />
        <div className="absolute -bottom-20 right-1/3 h-40 w-40 rounded-full bg-blue-300/20 blur-3xl" />

        <div className="relative z-10 flex items-center gap-4">
          <div className="flex h-14 w-14 items-center justify-center rounded-2xl border border-white/20 bg-white/10 text-3xl shadow-lg backdrop-blur-md transition-transform duration-300 hover:rotate-12 hover:scale-110">
            📋
          </div>

          <div>
            <p className="text-sm font-medium text-blue-100">
              Employee Leave Management
            </p>

            <h1 className="mt-1 text-2xl font-bold md:text-3xl">
              Leave History
            </h1>

            <p className="mt-2 text-sm text-blue-100">
              View and track all your leave applications.
            </p>
          </div>
        </div>
      </div>

      {/* Summary Cards */}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">

        {summaryCards.map((card, index) => (
          <div
            key={card.title}
            style={{ animationDelay: `${index * 100}ms` }}
            className="group rounded-2xl border border-white bg-white p-5 shadow-sm transition-all duration-300 hover:-translate-y-2 hover:shadow-xl animate-[fadeIn_0.6s_ease-out_both]"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">
                  {card.title}
                </p>

                <h2 className="mt-3 text-3xl font-extrabold text-gray-800 transition-transform duration-300 group-hover:scale-105">
                  {card.value}
                </h2>
              </div>

              <div className={`flex h-12 w-12 items-center justify-center rounded-xl text-xl font-bold transition-transform duration-300 group-hover:rotate-12 group-hover:scale-110 ${card.color}`}>
                {card.icon}
              </div>
            </div>
          </div>
        ))}

      </div>

      {/* History Table */}

      <div className="overflow-hidden rounded-2xl border border-white bg-white shadow-sm transition-shadow duration-300 hover:shadow-lg animate-[fadeIn_0.8s_ease-out]">

        <div className="flex flex-col justify-between gap-2 border-b border-gray-100 p-5 sm:flex-row sm:items-center md:p-6">

          <div>
            <h2 className="text-xl font-bold text-gray-800">
              All Leave Applications
            </h2>

            <p className="mt-1 text-sm text-gray-500">
              Your complete leave application records
            </p>
          </div>

          <span className="w-fit rounded-full border border-blue-200 bg-blue-50 px-4 py-2 text-xs font-bold text-blue-700">
            {history.length} Total Records
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full min-w-[850px] text-left">

            <thead>
              <tr className="bg-slate-50 text-xs uppercase tracking-wider text-gray-500">
                <th className="px-5 py-4 font-semibold">Leave Type</th>
                <th className="px-5 py-4 font-semibold">Start Date</th>
                <th className="px-5 py-4 font-semibold">End Date</th>
                <th className="px-5 py-4 font-semibold">Working Days</th>
                <th className="px-5 py-4 font-semibold">Reason</th>
                <th className="px-5 py-4 font-semibold">Status</th>
              </tr>
            </thead>

            <tbody>
              {history.length > 0 ? (
                history.map((item, index) => (
                  <tr
                    key={item.id ?? item.application_id ?? index}
                    style={{ animationDelay: `${index * 70}ms` }}
                    className="border-b border-gray-100 transition-colors duration-200 hover:bg-blue-50/60 animate-[fadeIn_0.4s_ease-out_both]"
                  >
                    <td className="px-5 py-4">
                      <div className="flex items-center gap-3">
                        <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-50 text-lg">
                          {getLeaveIcon(item.leave_type)}
                        </span>

                        <span className="text-sm font-semibold capitalize text-gray-700">
                          {item.leave_type}
                        </span>
                      </div>
                    </td>

                    <td className="px-5 py-4 text-sm text-gray-600">
                      {item.start_date}
                    </td>

                    <td className="px-5 py-4 text-sm text-gray-600">
                      {item.end_date}
                    </td>

                    <td className="px-5 py-4 text-sm font-semibold text-gray-700">
                      {item.working_days ?? "—"}
                    </td>

                    <td
                      className="max-w-[200px] truncate px-5 py-4 text-sm text-gray-500"
                      title={item.reason}
                    >
                      {item.reason}
                    </td>

                    <td className="px-5 py-4">
                      <span className={`inline-flex items-center gap-2 rounded-full border px-3 py-1.5 text-xs font-bold capitalize ${getStatusStyle(item.status)}`}>
                        <span className={`h-2 w-2 rounded-full ${
                          item.status?.toLowerCase() === "approved"
                            ? "bg-green-500"
                            : item.status?.toLowerCase() === "rejected"
                            ? "bg-red-500"
                            : item.status?.toLowerCase() === "pending"
                            ? "animate-pulse bg-amber-500"
                            : "bg-gray-400"
                        }`} />

                        {item.status}
                      </span>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={6} className="px-5 py-16 text-center">
                    <div className="animate-[fadeIn_0.5s_ease-out]">
                      <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl bg-blue-50 text-3xl">
                        📂
                      </div>

                      <h3 className="mt-4 font-bold text-gray-700">
                        No Leave History
                      </h3>

                      <p className="mt-2 text-sm text-gray-400">
                        Your leave applications will appear here.
                      </p>
                    </div>
                  </td>
                </tr>
              )}
            </tbody>

          </table>
        </div>

        <div className="border-t border-gray-100 bg-slate-50/70 px-5 py-4">
          <p className="text-xs text-gray-400">
            Showing {history.length} leave application records
          </p>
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

export default LeaveHistory;
