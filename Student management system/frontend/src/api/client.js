import axios from "axios";
import { SESSION_EXPIRED_KEY, TOKEN_KEY } from "../utils/constants";

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:5000/api/v1",
  headers: {
    "Content-Type": "application/json",
  },
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status;
    const requestUrl = error.config?.url || "";
    const isLoginRequest = requestUrl.includes("/auth/login");

    if (status === 401 && !isLoginRequest) {
      localStorage.removeItem(TOKEN_KEY);
      sessionStorage.setItem(SESSION_EXPIRED_KEY, "1");
      window.dispatchEvent(new Event("sms:unauthorized"));
    }

    return Promise.reject(error);
  }
);

export default apiClient;
