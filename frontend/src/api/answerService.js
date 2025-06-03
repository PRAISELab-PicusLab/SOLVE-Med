// src/api/chatService.js
import { BASE_URL } from "./config";

const API_URL = `${BASE_URL}/chat/answer`;

export async function askQuestion(body) {
  const res = await fetch(API_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!res.ok) {
    const msg = await res.text();
    throw new Error(msg || "Server error");
  }
  return res.json();
}
