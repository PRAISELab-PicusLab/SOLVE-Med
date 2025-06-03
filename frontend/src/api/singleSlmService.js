// src/api/singleSlmService.js
import { BASE_URL } from "./config";

export async function askSingleSlm(category, text) {
  const url = `${BASE_URL}/answer_slm/${encodeURIComponent(category)}`;
  const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
    });
  
    if (!res.ok) {
      const msg = await res.text();
      throw new Error(msg || "Server error");
    }
    const data = await res.json();
    return {
    category: data.categories[0],
    slm_answer: data.slm_answers[category],
    raw: data,
    };
  }
  