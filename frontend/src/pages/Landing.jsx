import Icon from "../components/Icon.jsx";
import Logo from "../components/Logo.jsx";
import { useAuth } from "../context/AuthContext.jsx";

const features = [
  ["lock", "Private conversations", "Talk openly. Your conversations are encrypted and never shared."],
  ["heart", "Emotional support", "Gentle, attentive replies, available whenever you need to be heard."],
  ["video", "Optional video sessions", "Prefer to speak? Start a face-to-face session only when you choose."],
];

const steps = [
  ["Say what’s on your mind", "Type or speak, in your own words and at your own pace."],
  ["Feel heard", "Empath listens, reflects back and helps you make sense of it."],
  ["Go at your pace", "Pause, return or switch to video whenever it feels right."],
];

export default function Landing({ navigate }) {
  const { user } = useAuth();
  const start = () => navigate(user ? "chat" : "signup");

  return (
    <div className="landing">
      <header className="landing-nav">
        <Logo onClick={() => navigate("")} />
        <nav>
          <a href="#/features" onClick={(e) => { e.preventDefault(); document.getElementById("features")?.scrollIntoView({ behavior: "smooth" }); }}>
            Features
          </a>
          {user ? (
            <button className="primary-button small" onClick={() => navigate("chat")} type="button">
              Open Empath
            </button>
          ) : (
            <>
              <button className="nav-link" onClick={() => navigate("login")} type="button">
                Log in
              </button>
              <button className="primary-button small" onClick={() => navigate("signup")} type="button">
                Sign up
              </button>
            </>
          )}
        </nav>
      </header>

      <section className="hero">
        <div className="hero-copy">
          <p className="eyebrow">Your AI emotional companion</p>
          <h1>A calm place to talk, reflect and feel heard.</h1>
          <p className="hero-lead">
            Empath is a private, judgement-free space to share what you’re feeling and receive thoughtful,
            caring responses, any time of day.
          </p>
          <div className="hero-actions">
            <button className="primary-button large" onClick={start} type="button">
              Get Started <Icon name="arrow" size={18} />
            </button>
            {!user && (
              <button className="secondary-button large" onClick={() => navigate("login")} type="button">
                Log in
              </button>
            )}
          </div>
          <p className="hero-note">Free to start. No credit card needed.</p>
        </div>

        <div className="hero-preview" aria-hidden="true">
          <div className="preview-window">
            <div className="message-row user static">
              <div className="message-bubble">I’ve had a heavy week and I can’t switch off.</div>
            </div>
            <div className="message-row assistant static">
              <span className="assistant-mark">
                <Icon name="spark" size={14} />
              </span>
              <div className="message-bubble">
                That sounds exhausting. I’m here. What’s been weighing on you the most?
              </div>
            </div>
            <div className="message-row assistant static">
              <span className="assistant-mark">
                <Icon name="spark" size={14} />
              </span>
              <div className="typing">
                <span />
                <span />
                <span />
              </div>
            </div>
            <div className="preview-composer">
              <span>Share what’s on your mind…</span>
              <span className="send-button">
                <Icon name="send" size={15} />
              </span>
            </div>
          </div>
        </div>
      </section>

      <section className="features" id="features">
        {features.map(([icon, title, text]) => (
          <div className="feature" key={title}>
            <span className="feature-icon">
              <Icon name={icon} size={20} />
            </span>
            <h3>{title}</h3>
            <p>{text}</p>
          </div>
        ))}
      </section>

      <section className="steps">
        <h2>Simple, by design</h2>
        <ol>
          {steps.map(([title, text], index) => (
            <li key={title}>
              <span className="step-number">{index + 1}</span>
              <div>
                <h3>{title}</h3>
                <p>{text}</p>
              </div>
            </li>
          ))}
        </ol>
      </section>

      <section className="cta">
        <h2>Ready when you are.</h2>
        <p>Take a breath. Start whenever it feels right.</p>
        <button className="primary-button large" onClick={start} type="button">
          Get Started
        </button>
      </section>

      <footer className="landing-footer">
        <span>© {new Date().getFullYear()} Empath</span>
        <p>
          Empath is an AI companion and not a substitute for professional care. If you’re in crisis, contact
          your local emergency services.
        </p>
      </footer>
    </div>
  );
}
