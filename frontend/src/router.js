import { useCallback, useEffect, useState } from "react";

// Tiny hash router: "#/chat" -> "chat", "#/" -> "".
function read() {
  return window.location.hash.replace(/^#\/?/, "").split("?")[0];
}

export function replaceRoute(to) {
  window.history.replaceState(null, "", `#/${to}`);
  window.dispatchEvent(new HashChangeEvent("hashchange"));
}

export function useRoute() {
  const [route, setRoute] = useState(read);

  useEffect(() => {
    const onChange = () => {
      setRoute(read());
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", onChange);
    return () => window.removeEventListener("hashchange", onChange);
  }, []);

  const navigate = useCallback((to) => {
    window.location.hash = `/${to}`;
  }, []);

  return [route, navigate];
}
