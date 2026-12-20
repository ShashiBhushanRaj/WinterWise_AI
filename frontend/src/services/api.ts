import axios, { type AxiosError, type InternalAxiosRequestConfig } from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

const TOKEN_KEY = "winterwise_access_token";

export const getAccessToken = (): string | null => {
  return sessionStorage.getItem(TOKEN_KEY);
};

export const setAccessToken = (token: string): void => {
  sessionStorage.setItem(TOKEN_KEY, token);
};

export const clearAccessToken = (): void => {
  sessionStorage.removeItem(TOKEN_KEY);
};

export const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  timeout: 20000,
  headers: {
    "Content-Type": "application/json",
    Accept: "application/json",
  },
});

api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = getAccessToken();

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      clearAccessToken();

      if (
        window.location.pathname !== "/login" &&
        window.location.pathname !== "/register"
      ) {
        window.location.assign("/login");
      }
    }

    return Promise.reject(error);
  },
);

export const getApiErrorMessage = (error: unknown): string => {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data as { detail?: string } | undefined;

    if (typeof detail?.detail === "string") {
      return detail.detail;
    }

    if (error.code === "ECONNABORTED") {
      return "The server took too long to respond.";
    }

    if (!error.response) {
      return "Unable to connect to the WINTERWISE server.";
    }
  }

  return "Something went wrong. Please try again.";
};
