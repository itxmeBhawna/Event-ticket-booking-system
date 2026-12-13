import { request } from "./client.js";

export const register = (data) =>
  request("/api/auth/register", { method: "POST", body: JSON.stringify(data) });

export const login = (data) =>
  request("/api/auth/login", { method: "POST", body: JSON.stringify(data) });

export const getCurrentUser = (token) =>
  request("/api/auth/me", { token });
