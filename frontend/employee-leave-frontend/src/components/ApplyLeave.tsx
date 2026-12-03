
import { useState } from "react";
import { api } from "../services/api";

function ApplyLeave({ onSuccess }: { onSuccess: () => void }) {
  const [leaveType, setLeaveType] = useState("annual");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [reason, setReason] = useState("");
  const [message, setMessage] = useState("");
  const [messageType, setMessageType] = useState<"success" | "error" | "">("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setMessage("");
    setMessageType("");

    if (endDate < startDate) {
      setMessage("End date cannot be before start date.");
      setMessageType("error");
      return;
    }

    try {
      setLoading(true);

      const result = await api.applyLeave({
        employee_id: "EMP001",
        leave_type: leaveType,
        start_date: startDate,
        end_date: endDate,
        reason,
      });

      setMessage(result.message || "Leave application submitted successfully!");
      setMessageType("success");

      setStartDate("");
      setEndDate("");
      setReason("");
      setLeaveType("annual");

      onSuccess();
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : "Something went wrong"
      );
      setMessageType("error");
    } finally {
      setLoading(false);
    }
  };

  const inputStyle =
    "w-full rounded-xl border border-gray-200 bg-gray-50/70 px-4 py-3 text-sm text-gray-700 outline-none transition-all duration-300 focus:border-blue-500 focus:bg-white focus:ring-4 focus:ring-blue-100 hover:border-blue-300";

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50/40 to-indigo-50/50 p-4 md:p-8">

      <div className="mx-auto max-w-3xl animate-[fadeIn_0.6s_ease-out]">

        {/* Header */}
        <div className="relative mb-7 overflow-hidden rounded-2xl bg-gradient-to-r from-blue-700 via-indigo-600 to-violet-600 p-7 text-white shadow-xl shadow-blue-200/50">

          <div className="absolute -right-10 -top-16 h-48 w-48 rounded-full bg-white/10 blur-2xl" />
          <div className="absolute -bottom-20 right-32 h-40 w-40 rounded-full bg-blue-300/20 blur-2xl" />

          <div className="relative z-10 flex items-center gap-4">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-white/20 text-3xl shadow-inner backdrop-blur-md">
              📅
            </div>

            <div>
              <p className="text-sm font-medium text-blue-100">
                Employee Leave Management
              </p>
              <h1 className="mt-1 text-2xl font-bold md:text-3xl">
                Apply for Leave
              </h1>
              <p className="mt-2 text-sm text-blue-100">
                Submit your leave request in a few simple steps.
              </p>
            </div>
          </div>
        </div>

        {/* Form Card */}
        <div className="overflow-hidden rounded-2xl border border-white bg-white shadow-xl shadow-slate-200/60 transition-all duration-300 hover:shadow-2xl">

          <div className="h-1.5 bg-gradient-to-r from-blue-500 via-indigo-500 to-violet-500" />

          <form onSubmit={handleSubmit} className="space-y-6 p-6 md:p-9">

            {/* Leave Type */}
            <div>
              <label className="mb-3 block text-sm font-semibold text-gray-700">
                Select Leave Type
              </label>

              <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">

                {[
                  {
                    value: "annual",
                    title: "Annual Leave",
                    icon: "🌴",
                    description: "Personal vacation",
                  },
                  {
                    value: "sick",
                    title: "Sick Leave",
                    icon: "🩺",
                    description: "Health and recovery",
                  },
                  {
                    value: "casual",
                    title: "Casual Leave",
                    icon: "☕",
                    description: "Personal activities",
                  },
                ].map((item) => (
                  <button
                    key={item.value}
                    type="button"
                    onClick={() => setLeaveType(item.value)}
                    className={`group rounded-xl border-2 p-4 text-left transition-all duration-300 hover:-translate-y-1 hover:shadow-md ${
                      leaveType === item.value
                        ? "border-blue-500 bg-blue-50 shadow-md shadow-blue-100"
                        : "border-gray-100 bg-gray-50 hover:border-blue-200"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="text-2xl transition-transform duration-300 group-hover:scale-125">
                        {item.icon}
                      </span>

                      {leaveType === item.value && (
                        <span className="flex h-5 w-5 items-center justify-center rounded-full bg-blue-600 text-xs text-white animate-[fadeIn_0.2s_ease-out]">
                          ✓
                        </span>
                      )}
                    </div>

                    <p className="mt-3 text-sm font-bold text-gray-800">
                      {item.title}
                    </p>

                    <p className="mt-1 text-xs text-gray-500">
                      {item.description}
                    </p>
                  </button>
                ))}
              </div>
            </div>

            {/* Dates */}
            <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">

              <div>
                <label className="mb-2 block text-sm font-semibold text-gray-700">
                  Start Date
                </label>

                <input
                  type="date"
                  value={startDate}
                  min={new Date().toISOString().split("T")[0]}
                  onChange={(e) => setStartDate(e.target.value)}
                  required
                  className={inputStyle}
                />
              </div>

              <div>
                <label className="mb-2 block text-sm font-semibold text-gray-700">
                  End Date
                </label>

                <input
                  type="date"
                  value={endDate}
                  min={startDate || new Date().toISOString().split("T")[0]}
                  onChange={(e) => setEndDate(e.target.value)}
                  required
                  className={inputStyle}
                />
              </div>
            </div>

            {/* Reason */}
            <div>
              <div className="mb-2 flex items-center justify-between">
                <label className="text-sm font-semibold text-gray-700">
                  Reason for Leave
                </label>

                <span className="text-xs text-gray-400">
                  {reason.length}/300
                </span>
              </div>

              <textarea
                value={reason}
                onChange={(e) => setReason(e.target.value)}
                required
                maxLength={300}
                rows={4}
                className={`${inputStyle} resize-none`}
                placeholder="Please describe the reason for your leave..."
              />
            </div>

            {/* Message */}
            {message && (
              <div
                className={`flex items-start gap-3 rounded-xl border p-4 animate-[fadeIn_0.3s_ease-out] ${
                  messageType === "success"
                    ? "border-green-200 bg-green-50 text-green-700"
                    : "border-red-200 bg-red-50 text-red-700"
                }`}
              >
                <span className="text-lg">
                  {messageType === "success" ? "✓" : "⚠"}
                </span>

                <p className="text-sm font-medium">{message}</p>
              </div>
            )}

            {/* Submit */}
            <div className="border-t border-gray-100 pt-5">

              <button
                type="submit"
                disabled={loading}
                className="group flex w-full items-center justify-center gap-3 rounded-xl bg-gradient-to-r from-blue-600 to-indigo-600 px-6 py-4 text-sm font-bold text-white shadow-lg shadow-blue-200 transition-all duration-300 hover:-translate-y-1 hover:from-blue-700 hover:to-indigo-700 hover:shadow-xl active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:translate-y-0"
              >
                {loading ? (
                  <>
                    <span className="h-5 w-5 animate-spin rounded-full border-2 border-white/30 border-t-white" />
                    Submitting Request...
                  </>
                ) : (
                  <>
                    Submit Leave Request
                    <span className="transition-transform duration-300 group-hover:translate-x-2">
                      →
                    </span>
                  </>
                )}
              </button>

              <p className="mt-4 text-center text-xs text-gray-400">
                Your leave request will be submitted for approval.
              </p>
            </div>

          </form>
        </div>
      </div>

      <style>{`
        @keyframes fadeIn {
          from {
            opacity: 0;
            transform: translateY(15px);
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

export default ApplyLeave;
