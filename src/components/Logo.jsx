import Icon from "./Icon.jsx";

export default function Logo({ onClick, size = "md" }) {
  return (
    <button className={`brand brand-${size}`} onClick={onClick} aria-label="Empath home" type="button">
      <span className="brand-mark">
        <Icon name="spark" size={size === "lg" ? 20 : 18} />
      </span>
      <span className="brand-name">Empath</span>
    </button>
  );
}
