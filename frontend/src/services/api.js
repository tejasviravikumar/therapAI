// FastAPI integration layer.
//
// By default Empath runs in demo mode with simulated responses so the full
// journey works without a server. To connect a FastAPI backend, set in .env:
//   VITE_USE_BACKEND=true
//   VITE_API_URL=http://localhost:8000/api
//   VITE_WS_URL=ws://localhost:8000/ws
//
// Expected endpoints:
//   POST /auth/signup           { name, email, password } -> { token, user }
//   POST /auth/login            { email, password }       -> { token, user }
//   POST /auth/forgot-password  { email }                 -> 204
//   POST /chat                  { conversation_id, message } -> { reply }
//   WS   /ws/session/{id}?token=...   video session events (JSON messages)

export const API_BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api";
export const WS_BASE_URL = import.meta.env.VITE_WS_URL ?? "ws://localhost:8000/ws";
// Use the real backend by default; demo mode remains available by explicitly setting false.
export const USE_BACKEND = import.meta.env.VITE_USE_BACKEND !== "false";

const TOKEN_KEY = "empath.token";
const USER_KEY = "empath.user";

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

export const session = {
  token() {
    const token = localStorage.getItem(TOKEN_KEY);
    if (token === "demo-token") {
      this.clear();
      return null;
    }
    return token;
  },
  user() {
    try {
      return JSON.parse(localStorage.getItem(USER_KEY));
    } catch {
      return null;
    }
  },
  save({ token, user }) {
    localStorage.setItem(TOKEN_KEY, token);
    localStorage.setItem(USER_KEY, JSON.stringify(user));
  },
  clear() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  },
};

async function request(path, { method = "GET", body } = {}) {
  const token = session.token();
  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError("We couldn’t reach Empath. Check your connection and try again.", 0);
  }
  if (!response.ok) {
    let detail;
    try {
      detail = (await response.json()).detail;
    } catch {
      /* no body */
    }
    throw new ApiError(typeof detail === "string" ? detail : "Something went wrong.", response.status);
  }
  return response.status === 204 ? null : response.json();
}

function nameFromEmail(email) {
  const part = email.split("@")[0].replace(/[._-]+/g, " ").trim();
  return part.replace(/\b\w/g, (c) => c.toUpperCase()) || "Friend";
}

export async function login({ email, password }) {
  if (USE_BACKEND) return request("/auth/login", { method: "POST", body: { email, password } });
  await wait(700);
  return { token: "demo-token", user: { name: nameFromEmail(email), email } };
}

export async function signup({ name, email, password }) {
  if (USE_BACKEND) return request("/auth/signup", { method: "POST", body: { name, email, password } });
  await wait(800);
  return { token: "demo-token", user: { name, email } };
}

export async function requestPasswordReset(email) {
  if (USE_BACKEND) return request("/auth/forgot-password", { method: "POST", body: { email } });
  await wait(700);
  return null;
}

export async function getUserSettings() {
  return request("/users/me/settings");
}

export async function updateUserSettings(settings) {
  return request("/users/me/settings", { method: "PATCH", body: settings });
}

export async function startVideoSession({ cameraEnabled, microphoneEnabled, consentGiven }) {
  return request("/video-sessions", {
    method: "POST",
    body: {
      camera_enabled: cameraEnabled,
      microphone_enabled: microphoneEnabled,
      consent_given: consentGiven,
    },
  });
}

export async function updateVideoSession(sessionId, state) {
  return request(`/video-sessions/${sessionId}`, { method: "PATCH", body: state });
}

export async function endVideoSession(sessionId) {
  return request(`/video-sessions/${sessionId}/end`, { method: "POST" });
}

export async function createChatSession() {
  return request("/chat/sessions", { method: "POST", body: {} });
}

export async function listConversations() {
  return request("/conversations");
}

export async function getConversation(conversationId) {
  return request(`/conversations/${conversationId}`);
}

const demoReplies = [
  "Thank you for sharing that. I’m listening. Would you like to stay with this feeling, or explore what might be behind it?",
  "That sounds like a lot to carry. What part of it feels most present for you right now?",
  "I hear you. There’s no rush here. What would feel supportive in this moment?",
];
let replyIndex = 0;

export async function sendChatMessage({ conversationId, message }) {
  if (USE_BACKEND) {
    const data = await request("/chat", {
      method: "POST",
      body: { conversation_id: conversationId, message },
    });
    return data.reply;
  }
  await wait(1400);
  return demoReplies[replyIndex++ % demoReplies.length];
}

// Opens a WebSocket for a live video session. Returns null in demo mode.
export function openSessionSocket(sessionId, { onMessage, onClose } = {}) {
  if (!USE_BACKEND) return null;
  const socket = new WebSocket(
    `${WS_BASE_URL}/session/${sessionId}?token=${encodeURIComponent(session.token() ?? "")}`,
  );
  socket.onmessage = (event) => {
    try {
      onMessage?.(JSON.parse(event.data));
    } catch {
      /* ignore malformed frames */
    }
  };
  socket.onclose = () => onClose?.();
  return socket;
}
