// src/components/MessageBubble.jsx
export default function MessageBubble({ text, from, lang }) {
  const isUser = from === "user";

  const flag = lang === "it" ? "🇮🇹" : "🇬🇧";
  const flagLabel = lang === "it" ? "Italiano" : "English";

  return (
    <div
      className={`bubble ${isUser ? "user-bubble" : ""}`}
      style={{ marginBottom: "15px" }}
    >
      <div style={{ fontSize: "0.75rem", marginBottom: "5px", opacity: 0.6 }}>
        {flag} {flagLabel}
      </div>
      <div>{text}</div>
    </div>
  );
}
