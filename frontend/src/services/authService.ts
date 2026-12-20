
import {
  api,
  setAccessToken,
  clearAccessToken,
} from "./api";

import type {
  LoginRequest,
  RegisterRequest,
  TokenResponse,
  User,
} from "../types/auth";

export const authService = {
  async register(data: RegisterRequest): Promise<User> {
    const response = await api.post<User>(
      "/auth/register",
      data,
    );

    return response.data;
  },

  async login(data: LoginRequest): Promise<User> {
    const response = await api.post<TokenResponse>(
      "/auth/login",
      data,
    );

    setAccessToken(response.data.access_token);

    return this.getCurrentUser();
  },

  async getCurrentUser(): Promise<User> {
    const response = await api.get<User>("/auth/me");
    return response.data;
  },

  logout(): void {
    clearAccessToken();
  },
};
