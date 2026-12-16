import { useEffect, useState } from "react";
import Icon from "../components/Icon.jsx";
import { getUserSettings, updateUserSettings, USE_BACKEND } from "../services/api.js";

const content = {
  settings: {
    icon: "settings",
    eyebrow: "Preferences",
    title: "Make Empath yours",
    lead: "Choose how Empath responds. Your experience stays calm, focused and personal.",
    items: [
      ["Gentle, concise replies", "Keep responses short and warm.", true],
      ["Voice dictation", "Allow the microphone button in chat.", true],
      ["Reduce motion", "Limit animations across the app.", false],
    ],
  },
  privacy: {
    icon: "privacy",
    eyebrow: "Your privacy",
    title: "A private space to reflect",
    lead: "Your conversations are treated with care. You’re always in control of what you share and keep.",
    items: [
      ["Save conversation history", "Keep recent chats in your sidebar.", true],
      ["Help improve Empath", "Share anonymous usage data.", false],
      ["Video analysis consent", "Allow AI analysis during video sessions.", true],
    ],
  },
};

function Switch({ checked, onChange, label }) {
  return (
    <button
      aria-checked={checked}
      aria-label={label}
      className={`switch ${checked ? "on" : ""}`}
      onClick={onChange}
      role="switch"
      type="button"
    >
      <span />
    </button>
  );
}

export default function SettingsPage({ type, onLogout }) {
  const page = content[type];
  const [values, setValues] = useState({});
  const [settingsError, setSettingsError] = useState("");
  const read = (key, fallback) => values[`${type}-${key}`] ?? fallback;

  useEffect(() => {
    if (!USE_BACKEND) return;
    let active = true;
    getUserSettings()
      .then(({ preferences = {}, privacy_settings: privacySettings = {} }) => {
        if (!active) return;
        const loaded = {};
        for (const [label, , initial] of content[type].items) {
          const value = type === "privacy" && label === "Save conversation history"
            ? privacySettings.save_conversations
            : preferences[label];
          loaded[`${type}-${label}`] = value ?? initial;
        }
        setValues((current) => ({ ...current, ...loaded }));
      })
      .catch((error) => setSettingsError(error.message));
    return () => { active = false; };
  }, [type]);

  async function toggle(label, initial) {
    const key = `${type}-${label}`;
    const next = !read(label, initial);
    const previous = read(label, initial);
    setValues((current) => ({ ...current, [key]: next }));
    setSettingsError("");
    if (!USE_BACKEND) return;
    try {
      if (type === "privacy" && label === "Save conversation history") {
        await updateUserSettings({ privacy_settings: { save_conversations: next } });
      } else {
        await updateUserSettings({ preferences: { [label]: next } });
      }
    } catch (error) {
      setValues((current) => ({ ...current, [key]: previous }));
      setSettingsError(error.message);
    }
  }

  return (
    <main className="info-view">
      <div className="info-inner">
        <span className="info-icon">
          <Icon name={page.icon} size={22} />
        </span>
        <p className="eyebrow">{page.eyebrow}</p>
        <h1>{page.title}</h1>
        <p className="info-lead">{page.lead}</p>
        <div className="settings-list">
          {page.items.map(([label, hint, initial]) => (
            <div className="setting-row" key={label}>
              <div>
                <strong>{label}</strong>
                <span>{hint}</span>
              </div>
              <Switch
                checked={read(label, initial)}
                label={label}
                onChange={() => toggle(label, initial)}
              />
            </div>
          ))}
        </div>
        {settingsError && <p className="form-error" role="alert">{settingsError}</p>}
        <button className="text-button" onClick={onLogout} type="button">
          <Icon name="logout" size={17} /> Log out
        </button>
      </div>
    </main>
  );
}
