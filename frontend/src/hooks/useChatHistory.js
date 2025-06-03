import { useState, useEffect } from "react";

export default function useChatHistory(sessionId = "solveMedChat") {
  const [messages, setMessages] = useState(() => {
    const cached = localStorage.getItem(sessionId);
    return cached ? JSON.parse(cached) : [];
  });

  useEffect(() => {
    localStorage.setItem(sessionId, JSON.stringify(messages));
  }, [messages, sessionId]);

  /* ---------- API ---------- */
  function addUser(text) {
    setMessages(prev => [...prev, { role: "user", content: text }]);
  }

  function addAI(payload) {
    const msg =
      typeof payload === "string"
        ? { role: "assistant", content: payload }
        : payload;

    setMessages(prev => [...prev, msg]);
  }

  function clear() {
    setMessages([]);
  }

  return { messages, addUser, addAI, clear };
}
