import { useState } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";

import apiClient from "./api/client.js";
import HealthPage from "./pages/HealthPage.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import SessionLandingPage from "./pages/SessionLandingPage.jsx";

export default function App() {
  const [user, setUser] = useState(null);

  function handleLogin(authData) {
    apiClient.defaults.headers.common.Authorization = `Bearer ${authData.access_token}`;
    setUser(authData.user);
  }

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/login" replace />} />
        <Route
          path="/login"
          element={<LoginPage onLogin={handleLogin} />}
        />
        <Route
          path="/dashboard"
          element={<SessionLandingPage user={user} />}
        />
        <Route path="/me" element={<SessionLandingPage user={user} />} />
        <Route path="/health" element={<HealthPage />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
