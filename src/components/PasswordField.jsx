import { useState } from "react";
import Icon from "./Icon.jsx";

export default function PasswordField({ id, label, value, onChange, onBlur, error, autoComplete, hint }) {
  const [visible, setVisible] = useState(false);
  return (
    <div className={`field ${error ? "invalid" : ""}`}>
      <label htmlFor={id}>{label}</label>
      <div className="input-wrap">
        <input
          aria-describedby={error ? `${id}-error` : undefined}
          aria-invalid={!!error}
          autoComplete={autoComplete}
          id={id}
          onBlur={onBlur}
          onChange={onChange}
          type={visible ? "text" : "password"}
          value={value}
        />
        <button
          aria-label={visible ? "Hide password" : "Show password"}
          aria-pressed={visible}
          className="reveal"
          onClick={() => setVisible((v) => !v)}
          type="button"
        >
          <Icon name={visible ? "eyeOff" : "eye"} size={18} />
        </button>
      </div>
      {error ? (
        <p className="field-error" id={`${id}-error`}>{error}</p>
      ) : (
        hint && <p className="field-hint">{hint}</p>
      )}
    </div>
  );
}
