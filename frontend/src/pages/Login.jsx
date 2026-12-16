import { useState } from "react";
import AuthLayout from "../components/AuthLayout.jsx";
import PasswordField from "../components/PasswordField.jsx";
import TextField from "../components/TextField.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { rules } from "./validation.js";

export default function Login({ navigate }) {
  const { login } = useAuth();
  const [values, setValues] = useState({ email: "", password: "" });
  const [touched, setTouched] = useState({});
  const [loading, setLoading] = useState(false);
  const [formError, setFormError] = useState("");

  const errors = {
    email: rules.email(values.email),
    password: rules.loginPassword(values.password),
  };
  const show = (field) => (touched[field] ? errors[field] : "");
  const bind = (field) => ({
    value: values[field],
    onChange: (event) => setValues((v) => ({ ...v, [field]: event.target.value })),
    onBlur: () => setTouched((t) => ({ ...t, [field]: true })),
    error: show(field),
  });

  async function submit(event) {
    event.preventDefault();
    setTouched({ email: true, password: true });
    setFormError("");
    if (errors.email || errors.password) return;
    setLoading(true);
    try {
      await login({ email: values.email.trim(), password: values.password });
      navigate("chat");
    } catch (error) {
      setFormError(error.message);
      setLoading(false);
    }
  }

  return (
    <AuthLayout
      footer={
        <>
          New to Empath?{" "}
          <button className="link" onClick={() => navigate("signup")} type="button">
            Create an account
          </button>
        </>
      }
      navigate={navigate}
      subtitle="Log in to continue your conversations."
      title="Welcome back"
    >
      <form className="auth-form" noValidate onSubmit={submit}>
        {formError && <p className="form-error" role="alert">{formError}</p>}
        <TextField autoComplete="email" id="email" label="Email" type="email" {...bind("email")} />
        <PasswordField autoComplete="current-password" id="password" label="Password" {...bind("password")} />
        <button className="link forgot" onClick={() => navigate("forgot")} type="button">
          Forgot password?
        </button>
        <button className="primary-button full" disabled={loading} type="submit">
          {loading ? <span className="spinner" /> : "Log in"}
        </button>
      </form>
    </AuthLayout>
  );
}
