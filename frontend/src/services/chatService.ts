import { api } from "./api";

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface ChatRequest {
  message: string;
  history: ChatMessage[];
}

export interface ChatResponse {
  reply: string;
  model: string;
  provider: string;
}

export const chatService = {
  async sendMessage(payload: ChatRequest): Promise<ChatResponse> {
    const response = await api.post<ChatResponse>("/chat", payload);

    return response.data;
  },
};
