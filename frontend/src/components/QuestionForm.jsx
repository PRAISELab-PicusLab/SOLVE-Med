import { useState, useRef, useEffect } from "react";
import useTranslation from "../hooks/useTranslation";

export default function QuestionForm({ onSubmit }) {
  const [question, setQuestion] = useState("");
  const [lang, setLang] = useState("it");
  const [translation, setTrans] = useState("");
  const { loading, error, run } = useTranslation();
  const textareaRef = useRef(null);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "60px";
      textareaRef.current.style.height = Math.min(textareaRef.current.scrollHeight, 300) + "px";
    }
  }, [question]);

  async function handleSend(e) {
    e.preventDefault();
    if (!question.trim()) return;

    let textForBackend = question;
    if (lang === "en") {
      const ita = translation || (await run(question, "en-it"));
      if (!ita) return;
      textForBackend = ita;
      setTrans(ita);
    }

    onSubmit(textForBackend);
    setQuestion("");
    setTrans("");
    setLang("it");

    if (textareaRef.current) {
      textareaRef.current.style.height = "60px";
    }
  }

  async function handleTranslate() {
    if (!question.trim()) return;
    const direction = lang === "it" ? "it-en" : "en-it";
    const translated = await run(question, direction);
    if (translated) setTrans(translated);
  }

  async function handleFlagClick() {
    const newLang = lang === "it" ? "en" : "it";
    if (question.trim()) {
      const dir = lang === "it" ? "it-en" : "en-it";
      const trans = await run(question, dir);
      if (trans) setQuestion(trans);
    }
    setLang(newLang);
    setTrans("");
  }

  const flagSrc = lang === "it"
    ? "https://flagcdn.com/w40/it.png"
    : "https://flagcdn.com/w40/gb.png";

  const altText = lang === "it" ? "Bandiera italiana" : "British flag";

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend(e);
    }
  };

  return (
    <>
      <form onSubmit={handleSend} className="input-form">
        <div className="input-row">
          <textarea
            ref={textareaRef}
            className="input-field textarea-input"
            placeholder={
              lang === "it"
                ? "Scrivi la tua domanda medica..."
                : "Type your medical question..."
            }
            value={question}
            onChange={(e) => {
              const val = e.target.value;
              setQuestion(val);
              if (!val.trim()) setLang("it");
              setTrans("");
            }}
            onKeyDown={handleKeyDown}
            style={{
              width: "100%",
              minHeight: "60px",
              maxHeight: "300px",
              resize: "none",
              overflowY: "auto",
              padding: "15px",
              fontSize: "16px",
              lineHeight: "1.5",
              border: "1px solid #ddd",
              borderRadius: "8px",
              boxShadow: "0 2px 5px rgba(0,0,0,0.05)",
            }}
          />
        </div>

        <div style={{
          display: "flex",
          gap: "10px",
          marginTop: "10px",
          justifyContent: "flex-end",
          alignItems: "center",
          flexWrap: "wrap"
        }}>
          <button
            type="button"
            className="flag-btn"
            onClick={handleFlagClick}
            title={lang === "it" ? "Switch to English input" : "Passa all'italiano"}
            style={{
              background: "none",
              border: "1px solid #ddd",
              borderRadius: "6px",
              padding: "6px 10px",
              cursor: "pointer",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              transition: "background-color 0.2s ease",
            }}
          >
            <img src={flagSrc} alt={altText} width="24" height="16" />
          </button>

          <button
            type="button"
            className="translate-btn"
            onClick={handleTranslate}
            disabled={!question.trim() || loading}
          >
            {loading
              ? "Translating..."
              : lang === "it"
                ? "Translate to EN"
                : "Traduci in IT"}
          </button>

          <button
            className="wow-button"
            type="submit"
            disabled={!question.trim() || loading}
          >
            Submit question
          </button>
        </div>

        {error && (
          <p className="error-msg" style={{ color: "#dc2626", marginTop: "10px" }}>
            {error}
          </p>
        )}
      </form>

      {translation && (
        <div className="translation-box" style={{
          marginTop: "15px",
          padding: "15px",
          backgroundColor: "#f8f9fa",
          borderRadius: "8px",
          border: "1px solid #e2e8f0"
        }}>
          <span className="translation-label" style={{ fontWeight: "500", color: "#4b5563" }}>
            {lang === "it" ? "English translation:" : "Traduzione in italiano:"}
          </span>
          <p style={{ margin: "8px 0 0 0" }}>{translation}</p>
        </div>
      )}
    </>
  );
}
