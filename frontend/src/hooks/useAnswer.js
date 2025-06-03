import { useState } from "react";
import { askQuestion } from "../api/answerService";

export default function useAnswer() {
  const [state, setState] = useState({
    status: "idle",   // idle | loading | success | error
    data:   null,
    error:  null,
    question: "",
  });

  async function submit(question) {
    setState({ status: "loading", data: null, error: null, question });
    try {
      const data = await askQuestion(question);
      setState({ status: "success", data, error: null, question });
    } catch (err) {
      setState({ status: "error", data: null, error: err.message, question });
    }
  }

  return { ...state, submit };
}
