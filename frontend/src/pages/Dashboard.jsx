import { useEffect, useState } from "react";
import ChatPanel from "../components/ChatPanel.jsx";
import Icon from "../components/Icon.jsx";
import Sidebar from "../components/Sidebar.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { createChatSession, getConversation, listConversations, sendChatMessage, USE_BACKEND } from "../services/api.js";
import SettingsPage from "./SettingsPage.jsx";
import VideoSession from "./VideoSession.jsx";

let counter = 0;
const uid = () => `id-${Date.now()}-${counter++}`;

const seed = [
  {
    id: "seed-1",
    title: "Evening reflection",
    messages: [
      { id: "m1", role: "user", text: "I’ve been feeling a little overwhelmed lately." },
      {
        id: "m2",
        role: "assistant",
        text: "I’m here with you. We can take this one thought at a time. What has been feeling heaviest today?",
      },
    ],
  },
  {
    id: "seed-2",
    title: "Finding a little calm",
    messages: [
      { id: "m3", role: "user", text: "How do I settle my mind before sleep?" },
      {
        id: "m4",
        role: "assistant",
        text: "A slow, gentle wind-down can help. Would you like to try a short breathing practice together?",
      },
    ],
  },
];

const titleFrom = (text) => (text.length > 30 ? `${text.slice(0, 30).trim()}…` : text);

export default function Dashboard({ section, navigate }) {
  const { user, logout } = useAuth();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [conversations, setConversations] = useState(USE_BACKEND ? [] : seed);
  const [activeId, setActiveId] = useState(null); // null = fresh, empty chat
  const [typingId, setTypingId] = useState(null);

  useEffect(() => {
    if (!USE_BACKEND) return;
    let active = true;
    listConversations()
      .then((items) => {
        if (active) setConversations(items.map((item) => ({ id: String(item.id), title: item.title, messages: [] })));
      })
      .catch(() => {});
    return () => { active = false; };
  }, []);

  const active = conversations.find((c) => c.id === activeId) ?? null;

  function go(to) {
    setMobileOpen(false);
    navigate(to);
  }

  function append(id, message) {
    setConversations((list) =>
      list.map((c) => (c.id === id ? { ...c, messages: [...c.messages, { id: uid(), ...message }] } : c)),
    );
  }

  async function send(text) {
    let id = activeId;
    if (!id) {
      if (USE_BACKEND) {
        try {
          id = (await createChatSession()).session_id;
        } catch (error) {
          const failedId = uid();
          setConversations((list) => [
            { id: failedId, title: titleFrom(text), messages: [
              { id: uid(), role: "user", text },
              { id: uid(), role: "assistant", text: error.message },
            ] },
            ...list,
          ]);
          setActiveId(failedId);
          return;
        }
      } else {
        id = uid();
      }
      setConversations((list) => [
        { id, title: titleFrom(text), messages: [{ id: uid(), role: "user", text }] },
        ...list,
      ]);
      setActiveId(id);
    } else {
      append(id, { role: "user", text });
    }
    setTypingId(id);
    try {
      append(id, { role: "assistant", text: await sendChatMessage({ conversationId: id, message: text }) });
    } catch (error) {
      append(id, { role: "assistant", text: error.message });
    } finally {
      setTypingId((current) => (current === id ? null : current));
    }
  }

  return (
    <div className={`app-shell ${collapsed ? "sidebar-collapsed" : ""} ${mobileOpen ? "mobile-open" : ""}`}>
      <Sidebar
        activeId={activeId}
        collapsed={collapsed}
        conversations={conversations}
        onHome={() => go("")}
        onLogout={() => {
          logout();
          navigate("");
        }}
        onNavigate={go}
        onNewChat={() => {
          setActiveId(null);
          go("chat");
        }}
        onSelect={async (id) => {
          setActiveId(String(id));
          go("chat");
          if (USE_BACKEND) {
            try {
              const conversation = await getConversation(id);
              setConversations((list) => list.map((item) => item.id === String(id)
                ? { ...item, messages: conversation.messages.map((message) => ({ ...message, id: String(message.id) })) }
                : item));
            } catch (error) {
              append(String(id), { role: "assistant", text: error.message });
            }
          }
        }}
        onToggle={() => setCollapsed((value) => !value)}
        section={section}
        user={user}
      />
      <button
        className="mobile-menu"
        onClick={() => setMobileOpen((value) => !value)}
        aria-label={mobileOpen ? "Close menu" : "Open menu"}
        type="button"
      >
        <Icon name={mobileOpen ? "close" : "menu"} size={20} />
      </button>
      {mobileOpen && <button className="sidebar-scrim" onClick={() => setMobileOpen(false)} aria-label="Close menu" type="button" />}

      {section === "chat" && <ChatPanel conversation={active} typing={typingId === activeId && !!activeId} onSend={send} />}
      {section === "video" && <VideoSession onBackToChat={() => go("chat")} />}
      {(section === "settings" || section === "privacy") && (
        <SettingsPage type={section} onLogout={() => { logout(); navigate(""); }} />
      )}
    </div>
  );
}
