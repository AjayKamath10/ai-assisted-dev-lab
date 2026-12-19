import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { getMe, loginRequest } from "../api/auth";
import { SESSION_EXPIRED_KEY, TOKEN_KEY } from "../utils/constants";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_KEY));
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(() => Boolean(localStorage.getItem(TOKEN_KEY)));

  const clearSession = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY);
    setToken(null);
    setUser(null);
  }, []);

  useEffect(() => {
    const handleUnauthorized = () => {
      clearSession();
    };
    window.addEventListener("sms:unauthorized", handleUnauthorized);
    return () => window.removeEventListener("sms:unauthorized", handleUnauthorized);
  }, [clearSession]);

  useEffect(() => {
    const storedToken = localStorage.getItem(TOKEN_KEY);
    if (!storedToken) {
      setIsLoading(false);
      return undefined;
    }

    let isCancelled = false;
    setIsLoading(true);

    getMe()
      .then((res) => {
        if (!isCancelled) {
          setUser(res.data);
          setIsLoading(false);
        }
      })
      .catch(() => {
        if (!isCancelled) {
          clearSession();
          setIsLoading(false);
        }
      });

    return () => {
      isCancelled = true;
    };
  }, [clearSession]);

  const login = useCallback(async (email, password) => {
    const res = await loginRequest({ email, password });
    const { access_token: accessToken, user: loggedInUser } = res.data;
    localStorage.setItem(TOKEN_KEY, accessToken);
    sessionStorage.removeItem(SESSION_EXPIRED_KEY);
    setToken(accessToken);
    setUser(loggedInUser);
    return loggedInUser;
  }, []);

  const logout = useCallback(() => {
    sessionStorage.removeItem(SESSION_EXPIRED_KEY);
    clearSession();
  }, [clearSession]);

  const value = {
    user,
    token,
    isLoading,
    isAuthenticated: Boolean(token && user),
    login,
    logout,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return ctx;
}
