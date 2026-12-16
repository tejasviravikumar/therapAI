import { createContext, useCallback, useContext, useMemo, useState } from "react";
import * as api from "../services/api.js";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => (api.session.token() ? api.session.user() : null));

  const finish = useCallback((result) => {
    api.session.save(result);
    setUser(result.user);
  }, []);

  const value = useMemo(
    () => ({
      user,
      login: async (credentials) => finish(await api.login(credentials)),
      signup: async (details) => finish(await api.signup(details)),
      logout() {
        api.session.clear();
        setUser(null);
      },
    }),
    [user, finish],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
