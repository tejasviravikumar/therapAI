import { useCallback, useEffect, useRef, useState } from "react";
import { TypingIndicator } from "../components/ChatPanel.jsx";
import Icon from "../components/Icon.jsx";
import {
  endVideoSession,
  openSessionSocket,
  sendChatMessage,
  startVideoSession,
  updateVideoSession,
} from "../services/api.js";

let counter = 0;
const uid = () => `v-${Date.now()}-${counter++}`;

function describeError(error) {
  switch (error?.name) {
    case "NotAllowedError":
    case "SecurityError":
      return {
        title: "Access was blocked",
        text: "Empath couldn’t use your camera or microphone. Allow access from the lock icon in your browser’s address bar, then try again.",
      };
    case "NotFoundError":
      return {
        title: "No camera or microphone found",
        text: "Connect a camera and microphone, then try again.",
      };
    case "NotReadableError":
      return {
        title: "Your devices are in use",
        text: "Another app may be using your camera or microphone. Close it and try again.",
      };
    default:
      return {
        title: "Something went wrong",
        text: "We couldn’t start your session. Please try again.",
      };
  }
}

function Status({ on, label }) {
  return (
    <span className={`indicator ${on ? "on" : ""}`}>
      <span /> {label}
    </span>
  );
}

export default function VideoSession({ onBackToChat }) {
  // idle -> consent -> requesting -> live | denied ; live -> ended
  const [phase, setPhase] = useState("idle");
  const [error, setError] = useState(null);
  const [micOn, setMicOn] = useState(true);
  const [camOn, setCamOn] = useState(true);
  const [notice, setNotice] = useState("");
  const [messages, setMessages] = useState([]);
  const [typing, setTyping] = useState(false);
  const [draft, setDraft] = useState("");

  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const socketRef = useRef(null);
  const mounted = useRef(true);
  const sessionId = useRef(uid());
  const backendSessionId = useRef(null);

  const stopAll = useCallback(() => {
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
    socketRef.current?.close();
    socketRef.current = null;
  }, []);

  useEffect(() => {
    mounted.current = true;
    return () => {
      mounted.current = false;
      stopAll();
      if (backendSessionId.current !== null) {
        endVideoSession(backendSessionId.current).catch(() => {});
        backendSessionId.current = null;
      }
    };
  }, [stopAll]);

  // Attach the stream to the preview whenever it should be visible.
  useEffect(() => {
    if (videoRef.current) {
      videoRef.current.srcObject = phase === "live" && camOn ? streamRef.current : null;
    }
  }, [phase, camOn]);

  // Only called from an explicit click on "Allow access".
  async function requestAccess() {
    if (!navigator.mediaDevices?.getUserMedia) {
      setError({
        title: "Not supported",
        text: "This browser can’t access a camera or microphone. Try a recent version of Chrome, Safari or Firefox.",
      });
      setPhase("denied");
      return;
    }
    setError(null);
    setPhase("requesting");
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true });
      if (!mounted.current) {
        stream.getTracks().forEach((track) => track.stop());
        return;
      }
      streamRef.current = stream;
      try {
        const record = await startVideoSession({ cameraEnabled: true, microphoneEnabled: true, consentGiven: true });
        backendSessionId.current = record.id;
      } catch (apiError) {
        setNotice(apiError.message);
      }
      socketRef.current = openSessionSocket(sessionId.current, {
        onMessage: (event) => {
          if (event.type === "reply") {
            setMessages((list) => [...list, { id: uid(), role: "assistant", text: event.text }]);
          } else if (event.type === "error") {
            setMessages((list) => [...list, { id: uid(), role: "assistant", text: event.detail }]);
          }
        },
      });
      setMicOn(true);
      setCamOn(true);
      setMessages([
        {
          id: uid(),
          role: "assistant",
          text: "Hi, I’m here. Take your time. Whenever you’re ready, tell me what’s on your mind.",
        },
      ]);
      setPhase("live");
    } catch (err) {
      if (mounted.current) {
        setError(describeError(err));
        setPhase("denied");
      }
    }
  }

  function toggleMic() {
    const next = !micOn;
    streamRef.current?.getAudioTracks().forEach((track) => {
      track.enabled = next;
    });
    setMicOn(next);
    if (backendSessionId.current !== null) {
      updateVideoSession(backendSessionId.current, { microphone_enabled: next }).catch(() => {});
    }
  }

  async function toggleCamera() {
    const stream = streamRef.current;
    if (!stream) return;
    setNotice("");
    if (camOn) {
      // Stop the track so the camera light actually turns off.
      stream.getVideoTracks().forEach((track) => {
        track.stop();
        stream.removeTrack(track);
      });
      setCamOn(false);
      if (backendSessionId.current !== null) {
        updateVideoSession(backendSessionId.current, { camera_enabled: false }).catch(() => {});
      }
      return;
    }
    try {
      const camera = await navigator.mediaDevices.getUserMedia({ video: true });
      if (!mounted.current || !streamRef.current) {
        camera.getTracks().forEach((track) => track.stop());
        return;
      }
      camera.getVideoTracks().forEach((track) => stream.addTrack(track));
      setCamOn(true);
      if (backendSessionId.current !== null) {
        updateVideoSession(backendSessionId.current, { camera_enabled: true }).catch(() => {});
      }
    } catch {
      setNotice("Couldn’t turn the camera back on. Check your browser permissions.");
    }
  }

  function endSession() {
    if (backendSessionId.current !== null) {
      endVideoSession(backendSessionId.current).catch(() => {});
      backendSessionId.current = null;
    }
    stopAll();
    setMessages([]);
    setTyping(false);
    setNotice("");
    setPhase("ended");
  }

  async function sendMessage(event) {
    event.preventDefault();
    const text = draft.trim();
    if (!text || typing) return;
    setDraft("");
    setMessages((list) => [...list, { id: uid(), role: "user", text }]);
    if (socketRef.current?.readyState === WebSocket.OPEN) {
      socketRef.current.send(JSON.stringify({ type: "message", text }));
      return;
    }
    setTyping(true);
    try {
      const reply = await sendChatMessage({ conversationId: sessionId.current, message: text });
      if (mounted.current) setMessages((list) => [...list, { id: uid(), role: "assistant", text: reply }]);
    } finally {
      if (mounted.current) setTyping(false);
    }
  }

  if (phase !== "live") {
    return (
      <main className="video-view video-gate">
        <div className="gate">
          {phase === "idle" && (
            <>
              <span className="info-icon">
                <Icon name="video" size={22} />
              </span>
              <p className="eyebrow">Optional · Private</p>
              <h1>Talk face to face</h1>
              <p className="info-lead">
                Start a private video conversation with Empath whenever speaking feels easier than typing.
              </p>
              <button className="primary-button large" onClick={() => setPhase("consent")} type="button">
                <Icon name="video" size={19} /> Start Video Session
              </button>
              <ul className="assurances">
                <li><Icon name="check" size={15} /> Nothing starts until you allow it</li>
                <li><Icon name="check" size={15} /> Sessions are not recorded</li>
                <li><Icon name="check" size={15} /> End the session at any time</li>
              </ul>
            </>
          )}

          {phase === "consent" && (
            <>
              <span className="info-icon">
                <Icon name="lock" size={22} />
              </span>
              <p className="eyebrow">Before we begin</p>
              <h1>Allow camera and microphone?</h1>
              <p className="info-lead">
                Empath needs your camera and microphone to hold a video conversation. While the session is
                live, AI analysis of your audio and video is active, and you’ll see a clear indicator. Your
                browser will ask for permission next.
              </p>
              <div className="gate-actions">
                <button className="primary-button" onClick={requestAccess} type="button">
                  Allow access
                </button>
                <button className="secondary-button" onClick={() => setPhase("idle")} type="button">
                  Not now
                </button>
              </div>
            </>
          )}

          {phase === "requesting" && (
            <>
              <span className="spinner large" aria-hidden="true" />
              <h1>Waiting for permission</h1>
              <p className="info-lead">Choose “Allow” in your browser’s prompt to start the session.</p>
            </>
          )}

          {phase === "denied" && (
            <>
              <span className="info-icon warn">
                <Icon name="alert" size={22} />
              </span>
              <h1>{error?.title}</h1>
              <p className="info-lead" role="alert">{error?.text}</p>
              <div className="gate-actions">
                <button className="primary-button" onClick={requestAccess} type="button">
                  Try again
                </button>
                <button className="secondary-button" onClick={onBackToChat} type="button">
                  Continue in chat
                </button>
              </div>
              <p className="gate-hint">Your camera and microphone stay off until access is granted.</p>
            </>
          )}

          {phase === "ended" && (
            <>
              <span className="info-icon">
                <Icon name="check" size={22} />
              </span>
              <h1>Session ended</h1>
              <p className="info-lead">Your camera and microphone are off. Thank you for taking this time.</p>
              <div className="gate-actions">
                <button className="primary-button" onClick={() => setPhase("consent")} type="button">
                  Start another session
                </button>
                <button className="secondary-button" onClick={onBackToChat} type="button">
                  Back to chat
                </button>
              </div>
            </>
          )}
        </div>
      </main>
    );
  }

  const analysisActive = micOn || camOn;

  return (
    <main className="video-view">
      <header className="video-header">
        <div>
          <span className="eyebrow">Private video session</span>
          <h1>Talk with Empath</h1>
        </div>
        <div className={`analysis-pill ${analysisActive ? "active" : ""}`} role="status">
          <span />
          {analysisActive ? "AI analysis active" : "AI analysis paused"}
        </div>
      </header>

      <div className="video-layout">
        <section className="camera-panel">
          <div className={`camera-preview ${camOn ? "camera-active" : ""}`}>
            <video ref={videoRef} autoPlay muted playsInline />
            {!camOn && (
              <div className="camera-placeholder">
                <span className="preview-avatar">
                  <Icon name="cameraOff" size={26} />
                </span>
                <strong>Camera is off</strong>
                <span>Empath can still hear you</span>
              </div>
            )}
            <div className="indicator-row">
              <Status on={camOn} label={camOn ? "Camera on" : "Camera off"} />
              <Status on={micOn} label={micOn ? "Mic on" : "Mic off"} />
              <Status on={analysisActive} label={analysisActive ? "Analysing audio/video" : "Analysis paused"} />
            </div>
          </div>

          {notice && <p className="media-error" role="alert">{notice}</p>}

          <div className="call-controls">
            <button
              className={`call-button ${!micOn ? "off" : ""}`}
              onClick={toggleMic}
              aria-pressed={micOn}
              type="button"
            >
              <Icon name={micOn ? "mic" : "micOff"} />
              <span>{micOn ? "Mute" : "Unmute"}</span>
            </button>
            <button
              className={`call-button ${!camOn ? "off" : ""}`}
              onClick={toggleCamera}
              aria-pressed={camOn}
              type="button"
            >
              <Icon name={camOn ? "camera" : "cameraOff"} />
              <span>{camOn ? "Camera off" : "Camera on"}</span>
            </button>
            <button className="call-button end" onClick={endSession} type="button">
              <Icon name="close" />
              <span>End session</span>
            </button>
          </div>
        </section>

        <aside className="conversation-panel">
          <div className="conversation-heading">
            <div>
              <span className="assistant-mark">
                <Icon name="spark" size={14} />
              </span>
              <div>
                <strong>Empath</strong>
                <span>Here with you</span>
              </div>
            </div>
          </div>
          <div className="transcript" aria-live="polite">
            {messages.map((message) => (
              <div className={`message-row ${message.role}`} key={message.id}>
                <div className="message-bubble">{message.text}</div>
              </div>
            ))}
            {typing && <TypingIndicator />}
          </div>
          <form className="panel-form" onSubmit={sendMessage}>
            <input
              aria-label="Type a message"
              onChange={(event) => setDraft(event.target.value)}
              placeholder="Type instead…"
              value={draft}
            />
            <button className="send-button" disabled={!draft.trim() || typing} type="submit" aria-label="Send message">
              <Icon name="send" size={16} />
            </button>
          </form>
          <div className="privacy-note">
            <Icon name="privacy" size={17} />
            <span>This session is private and is not being recorded.</span>
          </div>
        </aside>
      </div>
    </main>
  );
}
