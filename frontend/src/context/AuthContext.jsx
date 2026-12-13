import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import * as authApi from "../api/auth.js";

const AuthContext = createContext(null);
const STORAGE_KEY = "encore.access_token";

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem(STORAGE_KEY));
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(Boolean(token));

  const logout = useCallback(() => {
    localStorage.removeItem(STORAGE_KEY);
    setToken(null);
    setUser(null);
    setLoading(false);
  }, []);

  useEffect(() => {
    if (!token) {
      setLoading(false);
      return;
    }
    let active = true;
    authApi.getCurrentUser(token)
      .then((currentUser) => {
        if (active) setUser(currentUser);
      })
      .catch(() => {
        if (active) logout();
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [token, logout]);

  const signIn = useCallback(async (identifier, password) => {
    const result = await authApi.login({ identifier, password });
    const currentUser = await authApi.getCurrentUser(result.access_token);
    localStorage.setItem(STORAGE_KEY, result.access_token);
    setToken(result.access_token);
    setUser(currentUser);
    return currentUser;
  }, []);

  const signUp = useCallback(async ({ email, username, password }) => {
    await authApi.register({ email, username, password });
    return signIn(email, password);
  }, [signIn]);

  const value = useMemo(() => ({
    token,
    user,
    loading,
    signIn,
    signUp,
    logout,
  }), [token, user, loading, signIn, signUp, logout]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used within AuthProvider");
  return context;
}
