import { useEffect, useRef, useState } from "react";

import { chatService, type ChatMessage } from "../../services/chatService";
import "./SoloAIWidget.css";

const WELCOME_MESSAGE: ChatMessage = {
  role: "assistant",
  content:
    "Hi! I'm Solo AI, your WINTERWISE travel buddy. 🐘💗 Ask me anything about winter travel, snow safety, packing, or your journey!",
};

export default function SoloAIWidget() {
  const [isOpen, setIsOpen] = useState(false);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([WELCOME_MESSAGE]);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading]);

  const sendMessage = async () => {
    const message = input.trim();

    if (!message || loading) return;

    const previousMessages = messages;
    const userMessage: ChatMessage = {
      role: "user",
      content: message,
    };

    setMessages((current) => [...current, userMessage]);
    setInput("");
    setLoading(true);

    try {
      const history = previousMessages
        .filter((item) => item !== WELCOME_MESSAGE)
        .slice(-8)
        .map((item) => ({
          role: item.role,
          content: item.content,
        }));

      const response = await chatService.sendMessage({
        message,
        history,
      });

      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: response.reply,
        },
      ]);
    } catch (error: unknown) {
      let errorMessage =
        "I'm having trouble connecting right now. Please try again.";

      if (typeof error === "object" && error !== null && "response" in error) {
        const response = (
          error as {
            response?: {
              data?: { detail?: string };
            };
          }
        ).response;

        if (response?.data?.detail) {
          errorMessage = response.data.detail;
        }
      }

      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: errorMessage,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    void sendMessage();
  };

  return (
    <div className="solo-ai-root">
      {isOpen && (
        <section className="solo-ai-window" aria-label="Solo AI chat">
          <header className="solo-ai-header">
            <div className="solo-ai-brand">
              <div className="solo-ai-avatar">🐘</div>

              <div>
                <h3>Solo AI</h3>
                <span>
                  <span className="solo-ai-online-dot" />
                  Your Winter Travel Buddy
                </span>
              </div>
            </div>

            <button
              type="button"
              className="solo-ai-close"
              onClick={() => setIsOpen(false)}
              aria-label="Close Solo AI"
            >
              ×
            </button>
          </header>

          <div className="solo-ai-messages">
            {messages.map((item, index) => (
              <div
                key={`${index}-${item.role}`}
                className={`solo-ai-message-row ${
                  item.role === "user" ? "user-row" : "assistant-row"
                }`}
              >
                {item.role === "assistant" && (
                  <div className="solo-ai-small-avatar">🐘</div>
                )}

                <div
                  className={`solo-ai-bubble ${
                    item.role === "user" ? "user-bubble" : "assistant-bubble"
                  }`}
                >
                  {item.content}
                </div>
              </div>
            ))}

            {loading && (
              <div className="solo-ai-message-row assistant-row">
                <div className="solo-ai-small-avatar">🐘</div>

                <div className="solo-ai-bubble assistant-bubble solo-ai-typing">
                  Solo AI is thinking
                  <span>.</span>
                  <span>.</span>
                  <span>.</span>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          <form className="solo-ai-input-area" onSubmit={handleSubmit}>
            <input
              type="text"
              value={input}
              onChange={(event) => setInput(event.target.value)}
              placeholder="Ask Solo AI anything..."
              maxLength={2000}
              disabled={loading}
              aria-label="Message Solo AI"
            />

            <button
              type="submit"
              disabled={!input.trim() || loading}
              aria-label="Send message"
            >
              ➤
            </button>
          </form>

          <footer className="solo-ai-footer">
            <span>🐘 Powered by Qwen2.5 · Local AI</span>
          </footer>
        </section>
      )}

      <button
        type="button"
        className="solo-ai-launcher"
        onClick={() => setIsOpen((current) => !current)}
        aria-label={isOpen ? "Close Solo AI" : "Open Solo AI"}
      >
        <span className="solo-ai-launcher-elephant">🐘</span>
        <span className="solo-ai-launcher-label">Solo AI</span>
      </button>
    </div>
  );
}
