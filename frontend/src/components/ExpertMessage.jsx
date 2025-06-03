import MarkdownText from "./MarkdownText";

export default function ExpertMessage({ text, from, lang, onToggleLang }) {
  const isUser = from === "user";

  const flagSrc =
    lang === "it"
      ? "https://flagcdn.com/w40/it.png"
      : "https://flagcdn.com/w40/gb.png";

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: isUser ? "flex-end" : "flex-start",
        position: "relative",
        marginBottom: "24px",
      }}
    >
      <img
        onClick={onToggleLang}
        src={flagSrc}
        alt="Lang"
        width={24}
        height={16}
        style={{
          marginBottom: "6px",
          marginLeft: isUser ? "auto" : 0,
          borderRadius: "3px",
          boxShadow: "0 1px 2px rgba(0,0,0,0.15)",
          cursor: "pointer",
        }}
      />

      <div
        className={`bubble ${isUser ? "user-bubble" : ""}`}
        style={{
          borderRadius: "12px",
          padding: "12px 16px",
          backgroundColor: isUser ? "var(--bubble-user)" : "var(--bubble-ai)",
          color: "var(--text)",
          fontSize: "0.95rem",
          lineHeight: "1.5",
          maxWidth: "80%",
          boxShadow: "0 1px 4px rgba(0,0,0,0.08)",
        }}
      >
        <MarkdownText>{text}</MarkdownText>
      </div>
    </div>
  );
}
