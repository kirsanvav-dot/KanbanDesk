import type { BoardData } from "@/lib/kanban";

export type User = {
  username: string;
};

async function apiFetch(path: string, options: RequestInit = {}) {
  const response = await fetch(path, {
    ...options,
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  return response;
}

export async function fetchMe(): Promise<User | null> {
  const response = await apiFetch("/api/auth/me");
  if (response.status === 401) {
    return null;
  }
  if (!response.ok) {
    throw new Error("Failed to fetch current user");
  }
  return response.json();
}

export async function login(
  username: string,
  password: string
): Promise<User> {
  const response = await apiFetch("/api/auth/login", {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });

  if (response.status === 401) {
    throw new Error("Invalid credentials");
  }
  if (!response.ok) {
    throw new Error("Login failed");
  }

  return response.json();
}

export async function logout(): Promise<void> {
  const response = await apiFetch("/api/auth/logout", {
    method: "POST",
  });

  if (!response.ok) {
    throw new Error("Logout failed");
  }
}

export async function fetchBoard(): Promise<BoardData> {
  const response = await apiFetch("/api/board");
  if (!response.ok) {
    throw new Error("Failed to fetch board");
  }
  return response.json();
}

export async function saveBoard(board: BoardData): Promise<BoardData> {
  const response = await apiFetch("/api/board", {
    method: "PUT",
    body: JSON.stringify(board),
  });

  if (!response.ok) {
    throw new Error("Failed to save board");
  }

  return response.json();
}

export type ChatMessage = {
  role: "user" | "assistant";
  content: string;
};

export type ChatResponse = {
  reply: string;
  board: BoardData;
};

export async function sendChatMessage(
  message: string,
  history: ChatMessage[]
): Promise<ChatResponse> {
  const response = await apiFetch("/api/ai/chat", {
    method: "POST",
    body: JSON.stringify({ message, history }),
  });

  if (response.status === 503) {
    throw new Error("AI is not configured.");
  }
  if (response.status === 502) {
    throw new Error("AI returned an invalid response.");
  }
  if (!response.ok) {
    throw new Error("Chat request failed.");
  }

  return response.json();
}
