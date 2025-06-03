// src/api/translateService.js
import { BASE_URL } from "./config";

const TRANSLATE_URL = `${BASE_URL}/translate`;

/**
 * direction: "it-en" | "en-it"
 * @returns {Promise<string>}
 */
export async function translate(text, direction) {
  const res = await fetch(TRANSLATE_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, direction }),
  });

  if (!res.ok) {
    const msg = await res.text();
    throw new Error(msg || "Translation error");
  }
  const data = await res.json();
  return data.translated_text;
}
