import { useState, useEffect } from "react";
import { SPECIALTIES } from "../data/specialties";
import { askSingleSlm } from "../api/singleSlmService";
import Page from "../components/layout/PageContainer";
import ToggleMode from "../components/ToggleMode";
import useDarkMode from "../hooks/useDarkMode";
import useTranslation from "../hooks/useTranslation";
import ExpertMessage from "../components/ExpertMessage";
import LanguageToggle from "../components/LanguageToggle";

const loadingSteps = [
  "Consulting specialist 👩‍⚕️",
];

export default function Experts() {
  const [darkMode, toggleMode] = useDarkMode();
  const [lang, setLang] = useState("it");
  const [category, setCat] = useState(SPECIALTIES[8].key);
  const [question, setQ] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [stepIdx, setStepIdx] = useState(0);
  const { run: translate } = useTranslation();

  useEffect(() => {
    if (!loading) return;
    const id = setInterval(() => {
      setStepIdx((i) => (i + 1) % loadingSteps.length);
    }, 1300);
    return () => clearInterval(id);
  }, [loading]);

  async function handleTranslateToggle(index) {
    const msg = messages[index];
    const from = msg.langShown === "it" ? "it-en" : "en-it";

    const newText = msg.translatedText
      ? msg.translatedText
      : await translate(msg.text, from);

    if (!newText) return;

    const updated = [...messages];
    updated[index] = {
      ...msg,
      langShown: msg.langShown === "it" ? "en" : "it",
      translatedText: msg.translatedText || newText,
    };
    setMessages(updated);
  }

  async function handleSubmit(e) {
    e.preventDefault();
    if (!question.trim()) return;

    setLoading(true);
    const isEnglish = lang === "en";

    let itText = question;
    let enText = "";

    if (isEnglish) {
      // 🇬🇧 EN input → translate to IT
      const translated = await translate(question, "en-it");
      if (!translated) {
        setLoading(false);
        return;
      }
      itText = translated;
      enText = question;
    } else {
      // 🇮🇹 IT input → translate to EN
      const translated = await translate(question, "it-en");
      enText = translated || "";
    }

    const userMsg = {
      role: "user",
      text: isEnglish ? itText : question,
      langShown: "it",
      translatedText: isEnglish ? enText : enText,
    };

    setMessages((prev) => [...prev, userMsg]);
    setQ("");

    try {
      const res = await askSingleSlm(category, itText);
      const aiMsg = {
        role: "ai",
        text: res.slm_answer,
        langShown: "it",
        translatedText: "",
      };
      setMessages((prev) => [...prev, aiMsg]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "ai",
          text: "Errore nella risposta: " + err.message,
          langShown: "it",
          translatedText: "",
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function handleResetChat() {
    setMessages([]);
    setQ("");
    setLoading(false);
    setStepIdx(0);
  }

  return (
    <Page>
      <ToggleMode darkMode={darkMode} onToggle={toggleMode} />

      <div className="page-content">
        <div className="page-header">
          <h2 className="header">💬 Ask a specialist</h2>
          <p className="subtitle">
            Select a specialty, enter your medical question: our AI system uses a dedicated specialist model to provide a fast, 
            complete, and reliable answer.
          </p>
        </div>

        {messages.length === 0 ? (
          <form onSubmit={handleSubmit} className="input-form">
            <div className="input-row input-select-wrapper">
              <select
                className="input-select"
                value={category}
                onChange={(e) => setCat(e.target.value)}
              >
                {SPECIALTIES.map((s) => (
                  <option key={s.key} value={s.key}>
                    {s.label}
                  </option>
                ))}
              </select>
            </div>

            <div className="input-row">
              <input
                className="input-field"
                placeholder={
                  lang === "it"
                    ? "Scrivi la tua domanda medica..."
                    : "Type your medical question..."
                }
                value={question}
                onChange={(e) => setQ(e.target.value)}
                disabled={loading}
              />
            </div>

            <div className="input-row input-button-group">
              <LanguageToggle
                lang={lang}
                disabled={loading}
                onToggle={() => setLang((prev) => (prev === "it" ? "en" : "it"))}
              />
              <button
                className="wow-button"
                type="submit"
                disabled={!question.trim() || loading}
              >
                Send
              </button>
            </div>
          </form>
        ) : (
          <>
            <div className="chat">
              {messages.map((msg, i) => (
                <ExpertMessage
                  key={i}
                  text={
                    msg.langShown === "it"
                      ? msg.text
                      : msg.translatedText || msg.text
                  }
                  from={msg.role}
                  lang={msg.langShown}
                  onToggleLang={() => handleTranslateToggle(i)}
                />
              ))}

              {loading && (
                <div className="bubble loading-bubble left-aligned-bubble">
                  {loadingSteps[stepIdx]}
                </div>
              )}
            </div>

            <div style={{ textAlign: "center", marginTop: 30 }}>
              <button
                className="wow-button"
                onClick={handleResetChat}
                disabled={loading}
              >
                🔁 Ask another question
              </button>
            </div>
          </>
        )}

        <p className="disclaimer-text">
          The answers are provided for informational purposes only and
          do not constitute medical advice. Always consult a qualified
          healthcare professional for diagnosis and treatment.
        </p>
      </div>
    </Page>
  );
}
