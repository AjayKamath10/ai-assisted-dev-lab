import { createContext, useContext, useEffect, useState } from "react";

import { getMe, login as loginRequest } from "../api/auth.js";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(() => localStorage.getItem("sms_token"));
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isCurrent = true;
    const storedToken = localStorage.getItem("sms_token");

    if (!storedToken) {
      setIsLoading(false);
      return () => {
        isCurrent = false;
      };
    }

    getMe()
      .then((response) => {
        if (isCurrent) {
          setUser(response.data);
          setToken(storedToken);
        }
      })
      .catch(() => {
        if (isCurrent) {
          localStorage.removeItem("sms_token");
          setToken(null);
          setUser(null);
        }
      })
      .finally(() => {
        if (isCurrent) {
          setIsLoading(false);
        }
      });

    return () => {
      isCurrent = false;
    };
  }, []);

  async function signIn(email, password) {
    const response = await loginRequest({ email, password });
    const { access_token: accessToken, user: signedInUser } = response.data;
    localStorage.setItem("sms_token", accessToken);
    setToken(accessToken);
    setUser(signedInUser);
    return signedInUser;
  }

  function signOut() {
    localStorage.removeItem("sms_token");
    setToken(null);
    setUser(null);
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isLoading,
        login: signIn,
        logout: signOut,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return context;
}
