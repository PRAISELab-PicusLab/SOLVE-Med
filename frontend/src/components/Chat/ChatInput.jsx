import { useState } from "react";
import useTranslation from "../../hooks/useTranslation";
import LanguageToggle from "../LanguageToggle";

export default function ChatInput({ onSend, loading }) {
  const [text, setText] = useState("");
  const [lang, setLang] = useState("it");
  const { run } = useTranslation();

  async function handleFlagClick() {
    if (!text.trim()) {
      setLang(prev => (prev === "it" ? "en" : "it"));
      return;
    }
    const dir = lang === "it" ? "it-en" : "en-it";
    const tran = await run(text, dir);
    if (tran) {
      setText(tran);
      setLang(prev => (prev === "it" ? "en" : "it"));
    }
  }

  async function handleSubmit(e) {
    e.preventDefault();
    if (!text.trim()) return;

    let itText = text;
    if (lang === "en") {
      const t = await run(text, "en-it");
      if (!t) return;
      itText = t;
    }

    onSend(itText);

    setText("");
  }

  return (
    <form onSubmit={handleSubmit} className="input-form">
      <div className="input-row">
        <input
          className="input-field"
          placeholder={
            lang === "it"
              ? "Scrivi la tua domanda medica..."
              : "Type your medical question..."
          }
          value={text}
          onChange={(e) => setText(e.target.value)}
          disabled={loading}
        />
      </div>

      <div
        style={{
          display: "flex",
          gap: "10px",
          justifyContent: "flex-end",
          marginTop: "10px",
          alignItems: "center",
          flexWrap: "wrap",
        }}
      >
        <LanguageToggle
          lang={lang}
          disabled={loading}
          onToggle={handleFlagClick}
        />
        <button
          className="wow-button"
          type="submit"
          disabled={!text.trim() || loading}
        >
          Send
        </button>
      </div>
    </form>
  );
}
