import { useRef, useState } from "react";
import Icon from "./Icon.jsx";

export default function Composer({ onSend, disabled = false }) {
  const [message, setMessage] = useState("");
  const [fileName, setFileName] = useState("");
  const [listening, setListening] = useState(false);
  const fileRef = useRef(null);
  const recognitionRef = useRef(null);

  function submit(event) {
    event.preventDefault();
    const text = message.trim();
    if (!text || disabled) return;
    onSend(fileName ? `${text}\n(Attached: ${fileName})` : text);
    setMessage("");
    setFileName("");
  }

  // Voice dictation via the browser Speech API when available.
  function toggleDictation() {
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) return;
    if (listening) {
      recognitionRef.current?.stop();
      return;
    }
    const recognition = new Recognition();
    recognition.interimResults = false;
    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      setMessage((current) => (current ? `${current} ${transcript}` : transcript));
    };
    recognition.onend = () => setListening(false);
    recognition.onerror = () => setListening(false);
    recognitionRef.current = recognition;
    setListening(true);
    recognition.start();
  }

  return (
    <div className="composer-wrap">
      {fileName && (
        <div className="attachment-chip">
          <Icon name="clip" size={14} />
          <span>{fileName}</span>
          <button type="button" onClick={() => setFileName("")} aria-label="Remove attachment">
            <Icon name="close" size={13} />
          </button>
        </div>
      )}
      <form className="composer" onSubmit={submit}>
        <button
          type="button"
          className="composer-action"
          aria-label="Attach a file"
          onClick={() => fileRef.current?.click()}
        >
          <Icon name="clip" size={20} />
        </button>
        <input
          ref={fileRef}
          type="file"
          hidden
          onChange={(event) => setFileName(event.target.files?.[0]?.name ?? "")}
        />
        <input
          aria-label="Message Empath"
          onChange={(event) => setMessage(event.target.value)}
          placeholder={listening ? "Listening…" : "Share what’s on your mind…"}
          value={message}
        />
        <button
          type="button"
          className={`composer-action ${listening ? "recording" : ""}`}
          aria-label={listening ? "Stop dictation" : "Dictate with microphone"}
          aria-pressed={listening}
          onClick={toggleDictation}
        >
          <Icon name="mic" size={20} />
        </button>
        <button
          className="send-button"
          disabled={!message.trim() || disabled}
          type="submit"
          aria-label="Send message"
        >
          <Icon name="send" size={17} />
        </button>
      </form>
      <p className="composer-note">Empath is an AI companion and not a substitute for professional care.</p>
    </div>
  );
}
