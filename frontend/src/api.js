
import axios from "axios";

const configuredApiBaseUrl = import.meta.env.VITE_API_BASE_URL?.trim();
if (!configuredApiBaseUrl) {
  throw new Error(
    "Missing VITE_API_BASE_URL. Set the frontend API origin in frontend/.env.local; see frontend/README.md."
  );
}

let parsedApiBaseUrl;
try {
  parsedApiBaseUrl = new URL(configuredApiBaseUrl);
} catch {
  throw new Error(
    "Invalid VITE_API_BASE_URL. Use an absolute http:// or https:// API origin without credentials, path, query, or fragment."
  );
}

if (
  !["http:", "https:"].includes(parsedApiBaseUrl.protocol) ||
  !parsedApiBaseUrl.hostname ||
  parsedApiBaseUrl.username ||
  parsedApiBaseUrl.password ||
  parsedApiBaseUrl.pathname !== "/" ||
  parsedApiBaseUrl.search ||
  parsedApiBaseUrl.hash
) {
  throw new Error(
    "Invalid VITE_API_BASE_URL. Use an absolute http:// or https:// API origin without credentials, path, query, or fragment."
  );
}

const api = axios.create({
  baseURL: parsedApiBaseUrl.origin,
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use((config) => {
  const token =
    localStorage.getItem("access_token") ||
    sessionStorage.getItem("access_token");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

export default api;
