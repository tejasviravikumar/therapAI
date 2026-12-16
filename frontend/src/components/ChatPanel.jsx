import { useEffect, useRef } from "react";
import Composer from "./Composer.jsx";
import Icon from "./Icon.jsx";

const prompts = [
  ["Take a breath", "Help me slow down for a moment", "I need a quiet moment to collect my thoughts."],
  ["Talk it through", "Help me unpack what I’m feeling", "Can you help me make sense of how I’m feeling?"],
];

export function TypingIndicator() {
  return (
    <div className="message-row assistant typing-row">
      <span className="assistant-mark">
        <Icon name="spark" size={14} />
      </span>
      <div className="typing" role="status" aria-label="Empath is typing">
        <span />
        <span />
        <span />
      </div>
    </div>
  );
}

export default function ChatPanel({ conversation, typing, onSend }) {
  const endRef = useRef(null);
  const messages = conversation?.messages ?? [];

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages.length, typing, conversation?.id]);

  return (
    <main className="chat-view">
      <header className="mobile-header">
        <span className="mobile-brand">
          <span className="brand-mark">
            <Icon name="spark" size={16} />
          </span>
          Empath
        </span>
      </header>

      <div className={`chat-scroll ${messages.length === 0 ? "empty" : ""}`}>
        {messages.length === 0 ? (
          <>
            <section className="welcome">
              <div className="welcome-mark">
                <Icon name="spark" size={22} />
              </div>
              <h1>What’s on your mind?</h1>
              <p>A safe space to talk, reflect and feel heard.</p>
            </section>
            <div className="prompt-grid">
              {prompts.map(([title, text, message]) => (
                <button key={title} onClick={() => onSend(message)} type="button">
                  <span>{title}</span>
                  {text}
                  <Icon name="arrow" size={16} />
                </button>
              ))}
            </div>
          </>
        ) : (
          <div className="messages" aria-live="polite">
            {messages.map((message) => (
              <div className={`message-row ${message.role}`} key={message.id}>
                {message.role === "assistant" && (
                  <span className="assistant-mark">
                    <Icon name="spark" size={14} />
                  </span>
                )}
                <div className="message-bubble">{message.text}</div>
              </div>
            ))}
            {typing && <TypingIndicator />}
            <div ref={endRef} />
          </div>
        )}
      </div>
      <Composer onSend={onSend} disabled={typing} />
    </main>
  );
}
