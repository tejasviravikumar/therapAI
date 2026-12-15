import Icon from "./Icon.jsx";
import Logo from "./Logo.jsx";

export default function AuthLayout({ title, subtitle, children, footer, navigate }) {
  return (
    <div className="auth-page">
      <header className="auth-top">
        <Logo onClick={() => navigate("")} />
        <button className="text-button" onClick={() => navigate("")} type="button">
          <Icon name="arrowLeft" size={16} /> Back
        </button>
      </header>
      <main className="auth-main">
        <div className="auth-card">
          <h1>{title}</h1>
          <p className="auth-subtitle">{subtitle}</p>
          {children}
          <p className="auth-footer">{footer}</p>
        </div>
      </main>
      <p className="auth-privacy">
        <Icon name="lock" size={14} /> Your conversations are private and encrypted.
      </p>
    </div>
  );
}
