import { useState } from "react";
import AuthLayout from "../components/AuthLayout.jsx";
import PasswordField from "../components/PasswordField.jsx";
import TextField from "../components/TextField.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { rules } from "./validation.js";

export default function SignUp({ navigate }) {
  const { signup } = useAuth();
  const [values, setValues] = useState({ name: "", email: "", password: "", confirm: "" });
  const [touched, setTouched] = useState({});
  const [loading, setLoading] = useState(false);
  const [formError, setFormError] = useState("");

  const errors = {
    name: rules.name(values.name),
    email: rules.email(values.email),
    password: rules.newPassword(values.password),
    confirm: !values.confirm
      ? "Confirm your password."
      : values.confirm !== values.password
        ? "Passwords don’t match."
        : "",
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
    setTouched({ name: true, email: true, password: true, confirm: true });
    setFormError("");
    if (Object.values(errors).some(Boolean)) return;
    setLoading(true);
    try {
      await signup({ name: values.name.trim(), email: values.email.trim(), password: values.password });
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
          Already have an account?{" "}
          <button className="link" onClick={() => navigate("login")} type="button">
            Log in
          </button>
        </>
      }
      navigate={navigate}
      subtitle="A private space to talk, reflect and feel heard."
      title="Create your account"
    >
      <form className="auth-form" noValidate onSubmit={submit}>
        {formError && <p className="form-error" role="alert">{formError}</p>}
        <TextField autoComplete="name" id="name" label="Name" {...bind("name")} />
        <TextField autoComplete="email" id="email" label="Email" type="email" {...bind("email")} />
        <PasswordField
          autoComplete="new-password"
          hint="At least 10 characters, with a letter and a number."
          id="password"
          label="Password"
          {...bind("password")}
        />
        <PasswordField autoComplete="new-password" id="confirm" label="Confirm password" {...bind("confirm")} />
        <button className="primary-button full" disabled={loading} type="submit">
          {loading ? <span className="spinner" /> : "Create account"}
        </button>
      </form>
    </AuthLayout>
  );
}
