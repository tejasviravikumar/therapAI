import Icon from "./Icon.jsx";
import Logo from "./Logo.jsx";

function initials(name = "") {
  return (
    name
      .split(" ")
      .filter(Boolean)
      .slice(0, 2)
      .map((part) => part[0].toUpperCase())
      .join("") || "E"
  );
}

export default function Sidebar({
  collapsed,
  onToggle,
  section,
  conversations,
  activeId,
  user,
  onNewChat,
  onSelect,
  onNavigate,
  onLogout,
  onHome,
}) {
  return (
    <aside className={`sidebar ${collapsed ? "collapsed" : ""}`}>
      <div className="sidebar-top">
        <Logo onClick={onHome} />
        <button
          className="icon-button collapse-button"
          onClick={onToggle}
          aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          type="button"
        >
          <Icon name="chevron" size={18} />
        </button>
      </div>

      <button className="new-chat" onClick={onNewChat} type="button">
        <Icon name="plus" size={18} />
        <span>New chat</span>
      </button>

      <nav className="sidebar-nav" aria-label="Primary navigation">
        <div className="recents">
          <p className="nav-label">Recent</p>
          {conversations.map((conversation) => (
            <button
              className={`nav-item ${section === "chat" && conversation.id === activeId ? "active" : ""}`}
              key={conversation.id}
              onClick={() => onSelect(conversation.id)}
              title={conversation.title}
              type="button"
            >
              <Icon name="message" size={17} />
              <span>{conversation.title}</span>
            </button>
          ))}
        </div>

        <div className="sidebar-bottom">
          <button
            className={`nav-item video-nav ${section === "video" ? "active" : ""}`}
            onClick={() => onNavigate("video")}
            type="button"
          >
            <Icon name="video" size={18} />
            <span>Video session</span>
          </button>
          <button
            className={`nav-item ${section === "settings" ? "active" : ""}`}
            onClick={() => onNavigate("settings")}
            type="button"
          >
            <Icon name="settings" size={18} />
            <span>Settings</span>
          </button>
          <button
            className={`nav-item ${section === "privacy" ? "active" : ""}`}
            onClick={() => onNavigate("privacy")}
            type="button"
          >
            <Icon name="privacy" size={18} />
            <span>Privacy</span>
          </button>
          <div className="profile">
            <span className="avatar">{initials(user?.name)}</span>
            <div className="profile-copy">
              <strong>{user?.name}</strong>
              <span>{user?.email}</span>
            </div>
            <button className="icon-button" onClick={onLogout} aria-label="Log out" title="Log out" type="button">
              <Icon name="logout" size={18} />
            </button>
          </div>
        </div>
      </nav>
    </aside>
  );
}
