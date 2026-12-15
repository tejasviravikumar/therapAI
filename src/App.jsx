import { useEffect } from "react";
import { useAuth } from "./context/AuthContext.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import ForgotPassword from "./pages/ForgotPassword.jsx";
import Landing from "./pages/Landing.jsx";
import Login from "./pages/Login.jsx";
import SignUp from "./pages/SignUp.jsx";
import { replaceRoute, useRoute } from "./router.js";

const PRIVATE = ["chat", "video", "settings", "privacy"];
const PUBLIC_AUTH = ["login", "signup", "forgot"];

export default function App() {
  const { user } = useAuth();
  const [route, navigate] = useRoute();

  // Guard routes: private screens need a session, auth screens redirect signed-in users.
  let effective = route;
  if (!PRIVATE.includes(route) && !PUBLIC_AUTH.includes(route)) effective = "";
  if (PRIVATE.includes(route) && !user) effective = "login";
  if (PUBLIC_AUTH.includes(route) && user) effective = "chat";

  useEffect(() => {
    if (effective !== route) replaceRoute(effective);
  }, [effective, route]);

  if (PRIVATE.includes(effective)) return <Dashboard navigate={navigate} section={effective} />;
  if (effective === "login") return <Login navigate={navigate} />;
  if (effective === "signup") return <SignUp navigate={navigate} />;
  if (effective === "forgot") return <ForgotPassword navigate={navigate} />;
  return <Landing navigate={navigate} />;
}
