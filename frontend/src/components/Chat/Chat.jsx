import useFakeLoading from "../../hooks/useFakeLoading";
import Bubble       from "./Bubble";
import Spinner      from "./Spinner";
import FinalAnswer  from "./FinalAnswerBox";
import ExpertCard   from "./ExpertCard";
import { useState } from "react";

export default function Chat({
  phase,          // idle | loading | success | error
  question,
  answerData,
  errorMsg,
  onRestart,
}) {
  const [showExperts, setShowExperts] = useState(false);
  const [loadingStep]                 = useFakeLoading(phase === "loading");

  const expertAnswers = (() => {
    if (!answerData?.categories) return {};
    const labels = answerData.categories;
    const raw    = answerData.slm_answers || {};
    return Object.keys(raw).reduce((acc, key, idx) => {
      acc[labels[idx] ?? key] = raw[key];
      return acc;
    }, {});
  })();

  /* --------------------------- RENDER -------------------------- */
  if (phase === "idle") return null;

  return (
    <div className="chat">
      <Bubble user>{question}</Bubble>

      {phase === "loading" && (
        <>
          <Bubble loading>
            {[
                "Classifying question 🧠",
                "Consulting specialists 👩‍⚕️",
                "Collecting answers 📬",
                "Synthesizing final report 🤖",
            ][loadingStep]}
          </Bubble>
          <Spinner />
        </>
      )}

      {phase === "error" && <p className="error-msg">Error: {errorMsg}</p>}

      {phase === "success" && (
        <>
          <FinalAnswer answer={answerData.final_answer} />

          {/* toggle specialists */}
          {Object.keys(expertAnswers).length > 0 && (
            <>
              <button
                className="expert-toggle-btn"
                onClick={() => setShowExperts(v => !v)}
              >
                {showExperts
                  ? "Hide specialist answers"
                  : `Show specialist answers (${Object.keys(expertAnswers).length})`}
              </button>

              {showExperts && (
                <div className="expert-group">
                  {Object.entries(expertAnswers).map(([label, ans]) => (
                    <ExpertCard key={label} label={label} text={ans} mini />
                  ))}
                </div>
              )}
            </>
          )}
        </>
      )}

      {phase !== "loading" && (
        <button className="wow-button" onClick={onRestart}>
          🔁 Ask another question
        </button>
      )}
    </div>
  );
}
