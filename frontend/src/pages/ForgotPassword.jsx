import { useState } from "react";
import AuthLayout from "../components/AuthLayout.jsx";
import Icon from "../components/Icon.jsx";
import TextField from "../components/TextField.jsx";
import { requestPasswordReset } from "../services/api.js";
import { rules } from "./validation.js";

export default function ForgotPassword({ navigate }) {
  const [email, setEmail] = useState("");
  const [touched, setTouched] = useState(false);
  const [loading, setLoading] = useState(false);
  const [sent, setSent] = useState(false);
  const [formError, setFormError] = useState("");
  const error = touched ? rules.email(email) : "";

  async function submit(event) {
    event.preventDefault();
    setTouched(true);
    setFormError("");
    if (rules.email(email)) return;
    setLoading(true);
    try {
      await requestPasswordReset(email.trim());
      setSent(true);
    } catch (err) {
      setFormError(err.message);
    } finally {
      setLoading(false);
    }
  }

  const back = (
    <button className="link" onClick={() => navigate("login")} type="button">
      Back to log in
    </button>
  );

  return (
    <AuthLayout
      footer={back}
      navigate={navigate}
      subtitle={sent ? "" : "Enter your email and we’ll send you a link to reset it."}
      title={sent ? "Check your inbox" : "Reset your password"}
    >
      {sent ? (
        <div className="sent-note">
          <span className="info-icon">
            <Icon name="check" size={22} />
          </span>
          <p>
            If an account exists for <strong>{email}</strong>, a reset link is on its way.
          </p>
        </div>
      ) : (
        <form className="auth-form" noValidate onSubmit={submit}>
          {formError && <p className="form-error" role="alert">{formError}</p>}
          <TextField
            autoComplete="email"
            error={error}
            id="email"
            label="Email"
            onBlur={() => setTouched(true)}
            onChange={(event) => setEmail(event.target.value)}
            type="email"
            value={email}
          />
          <button className="primary-button full" disabled={loading} type="submit">
            {loading ? <span className="spinner" /> : "Send reset link"}
          </button>
        </form>
      )}
    </AuthLayout>
  );
}
