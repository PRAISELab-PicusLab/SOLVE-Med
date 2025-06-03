import { useState, useEffect } from "react";
import MessageList from "./MessageList";
import ChatInput from "./ChatInput";
import useChatHistory from "../../hooks/useChatHistory";
import { askQuestion } from "../../api/answerService";

const loadingSteps = [
  "Classifying question 🧠",
  "Consulting specialists 👩‍⚕️",
  "Collecting answers 📬",
  "Synthesizing final report 🤖",
];

export default function ChatBox() {
  const { messages, addUser, addAI, clear } = useChatHistory();

  const [loading, setLoading] = useState(false);
  const [stepIdx, setStepIdx] = useState(0);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!loading) return;
    const id = setInterval(() => setStepIdx(i => (i + 1) % loadingSteps.length), 1000);
    return () => clearInterval(id);
  }, [loading]);

  async function handleSend(textInItaliano) {
    addUser(textInItaliano);
    setLoading(true);
    setStepIdx(0);
    setError("");

    try {
      const data = await askQuestion({
        thread: [...messages, { role: "user", content: textInItaliano }],
      });

      const expertTexts = Object.values(data.expert_cards || {});
      const labels = data.categories?.length === expertTexts.length
        ? data.categories
        : Object.keys(data.expert_cards || {});
      const probMap = data.probabilities || {};

      const expertsArr = [];

      if (data.reform_q) {
        expertsArr.push({
          label: "Reformulated question",
          text: data.reform_q,
          prob: null,
        });
      }

      labels.forEach((lbl, idx) => {
        expertsArr.push({
          label: lbl,
          text: expertTexts[idx] || "",
          prob: probMap[lbl] ?? null,
        });
      });

      addAI({
        role: "assistant",
        content: data.final_answer,
        experts: expertsArr,
      });

    } catch (err) {
      setError(err.message || "Server error");
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <MessageList items={messages} />

      {loading && (
        <div
          className="bubble loading-bubble"
          style={{
            maxWidth: "fit-content",
            alignSelf: "center",
            padding: "10px 16px",
            fontStyle: "italic",
            fontSize: "0.95rem",
            backgroundColor: "var(--bubble-ai)",
            color: "var(--text)",
            borderRadius: "20px",
            boxShadow: "0 2px 6px rgba(0,0,0,0.08)",
            marginTop: "12px",
          }}
        >
          {loadingSteps[stepIdx]}
        </div>
      )}

      {error && <p className="error-msg">{error}</p>}

      <ChatInput onSend={handleSend} loading={loading} />

      <button
        className="clear-chat-btn"
        onClick={clear}
        style={{ marginTop: 20 }}
      >
        Clear chat
      </button>
    </>
  );
}
