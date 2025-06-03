import { useEffect, useState } from "react";

const steps = [
    "Classifying question 🧠",
    "Consulting specialists 👩‍⚕️",
    "Collecting answers 📬",
    "Synthesizing final report 🤖",
];

export default function useFakeLoading(active) {
  const [step, setStep] = useState(0);

  useEffect(() => {
    if (!active) return;
    const id = setInterval(() => setStep(s => (s + 1) % steps.length), 1000);
    return () => clearInterval(id);
  }, [active]);

  return [step, steps[step]];
}
