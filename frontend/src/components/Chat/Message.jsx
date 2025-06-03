import { useState } from "react";
import MarkdownText from "../MarkdownText";
import useTranslation from "../../hooks/useTranslation";

export default function Message({ role, content, experts = [] }) {
  const isUser = role === "user";

  const [isTranslated, setIsTranslated] = useState(false);
  const [translatedMain, setTranslatedMain] = useState("");
  const [translatedCards, setTranslatedCards] = useState([]);
  const [translatedReform, setTranslatedReform] = useState("");

  const { loading, error, run } = useTranslation();

  const srcLang = "it";
  const targetLang = srcLang === "it" ? "en" : "it";

  const mainText = isTranslated ? translatedMain || content : content;
  const reformulated = experts.find(e => e.label === "Reformulated question");
  const trueExperts = experts.filter(e => e.label !== "Reformulated question");

  const cardTexts =
    isTranslated && translatedCards.length > 0
      ? translatedCards
      : trueExperts.map(e => e.text);

  const flagSrc = isTranslated
    ? "https://flagcdn.com/w40/gb.png"
    : "https://flagcdn.com/w40/it.png";

  async function translateMainContent() {
    if (!translatedMain) {
      try {
        const translated = await run(content, `${srcLang}-${targetLang}`);
        if (translated) setTranslatedMain(translated);
      } catch (err) {
        console.error("Main translation error:", err);
      }
    }
  }

  async function translateExpertCards() {
    if (trueExperts.length && translatedCards.length === 0) {
      try {
        const results = await Promise.all(
          trueExperts.map((e) =>
            run(e.text, `${srcLang}-${targetLang}`)
              .then(translated => translated || e.text)
              .catch(() => e.text)
          )
        );
        setTranslatedCards(results);
      } catch (err) {
        console.error("Card translation error:", err);
      }
    }
  }

  async function translateReformulated() {
    if (reformulated && !translatedReform) {
      try {
        const res = await run(reformulated.text, `${srcLang}-${targetLang}`);
        if (res) setTranslatedReform(res);
      } catch (err) {
        console.error("Reformulated translation error:", err);
      }
    }
  }

  async function toggleTranslation() {
    if (isTranslated) {
      setIsTranslated(false);
      return;
    }

    await translateMainContent();
    if (!isUser) {
      await translateExpertCards();
      await translateReformulated();
    }
    setIsTranslated(true);
  }

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: isUser ? "flex-end" : "flex-start",
        marginBottom: "24px",
      }}
    >
      <img
        onClick={toggleTranslation}
        src={flagSrc}
        alt="Lang"
        width={24}
        height={16}
        style={{
          marginBottom: "6px",
          borderRadius: "3px",
          boxShadow: "0 1px 2px rgba(0,0,0,0.15)",
          cursor: "pointer",
          alignSelf: isUser ? "flex-end" : "flex-start",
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
        {/* History Packing */}
        {!isUser && reformulated && (
          <details className="history-details">
            <summary className="history-summary-button">
              <span>History Packing</span>
              <span className="arrow-symbol">{'›'}</span>
            </summary>
            <div className="history-content">
              <MarkdownText>
                {isTranslated && translatedReform ? translatedReform : reformulated.text}
              </MarkdownText>
            </div>
          </details>
        )}

        {isUser ? (
          <p style={{ margin: 0 }}>{mainText}</p>
        ) : (
          <MarkdownText>{mainText}</MarkdownText>
        )}

        {error && (
          <span style={{ fontSize: "0.8rem", color: "red", marginTop: "6px" }}>
            {error}
          </span>
        )}

        {!isUser && trueExperts.length > 0 && (
          <details className="experts-dropdown" style={{ marginTop: "16px" }}>
            <summary>Show specialist answers ({trueExperts.length})</summary>
            <div className="expert-group">
              {trueExperts.map(({ label, prob }, idx) => (
                <article key={label} className="expert-card mini">
                  <h5>
                    {label}
                    {prob != null && ` (${Math.round(prob * 100)}%)`}
                  </h5>
                  <MarkdownText>{cardTexts[idx]}</MarkdownText>
                </article>
              ))}
            </div>
          </details>
        )}
      </div>
    </div>
  );
}
