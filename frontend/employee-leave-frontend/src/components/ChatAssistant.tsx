
import { useEffect, useRef, useState } from "react";
import { api } from "../services/api";

type ChatMessage = {
  role: "user" | "assistant";
  content: string;
};

function ChatAssistant() {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: "assistant",
      content:
        "Hello! 👋 I am your Employee Leave Assistant. How can I help you today?",
    },
  ]);

  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto scroll to latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading]);

  const cancelChat = () => {
    setMessages((prev) => [
      ...prev,
      {
        role: "assistant",
        content: "Your chat conversation has been cancelled. 😊",
      },
    ]);

    setInput("");
  };

  const handleSend = async () => {
    const message = input.trim();

    if (!message || loading) return;

    const normalized = message.toLowerCase();

    setMessages((prev) => [
      ...prev,
      { role: "user", content: message },
    ]);

    setInput("");

    if (["cancel", "stop", "exit"].includes(normalized)) {
      cancelChat();
      return;
    }

    try {
      setLoading(true);

      const result = await api.chat(message);

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: result.reply || "No response received.",
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content:
            error instanceof Error
              ? error.message
              : "Unable to contact assistant.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-wrapper">
      <div className="chat-card">

        {/* Header */}
        <div className="chat-header">
          <div className="flex items-center gap-3">
            <div className="chat-avatar">
              🤖
            </div>

            <div>
              <h2 className="text-lg font-bold text-white">
                Employee Leave Assistant
              </h2>

              <div className="flex items-center gap-2 mt-1">
                <span className="online-dot"></span>
                <span className="text-xs text-blue-100">
                  Online • Ready to help
                </span>
              </div>
            </div>
          </div>

          <div className="text-2xl animate-pulse">
            ✨
          </div>
        </div>

        {/* Chat Messages */}
        <div className="chat-messages">

          <div className="text-center mb-5">
            <span className="date-label">
              TODAY
            </span>
          </div>

       {messages.map((message, index) => (
  <div
    key={index}
    className={`message-bubble max-w-[85%] p-4 rounded-xl whitespace-pre-wrap break-words leading-7 ${
      message.role === "user"
        ? "ml-auto bg-blue-600 text-white"
        : "bg-gray-100 text-gray-800"
    }`}
  >
    {message.content}
  </div>
))}

          {/* Typing Animation */}
          {loading && (
            <div className="message-row assistant-row">
              <div className="message-avatar">
                🤖
              </div>

              <div className="typing-bubble">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Section */}
        <div className="chat-footer">

          <div className="flex items-center justify-between mb-3">
            <span className="text-sm font-semibold text-gray-700">
              Ask me anything
            </span>

            <span className="text-xs text-gray-400">
              Powered by Leave Assistant
            </span>
          </div>

          <div className="chat-input-container">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") handleSend();
              }}
              placeholder="Type your message here..."
              disabled={loading}
              className="chat-input"
            />

            <button
              onClick={handleSend}
              disabled={loading || !input.trim()}
              className="send-button"
              title="Send message"
            >
              <span>➤</span>
            </button>
          </div>

          <div className="flex justify-between items-center mt-3">
            <p className="text-xs text-gray-400">
              Press Enter to send
            </p>

            <button
              onClick={cancelChat}
              disabled={loading}
              className="cancel-button"
            >
              <span>✕</span> End Chat
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default ChatAssistant;
