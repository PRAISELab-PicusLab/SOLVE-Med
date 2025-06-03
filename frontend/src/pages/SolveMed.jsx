import Header       from "../components/Header";
import ToggleMode   from "../components/ToggleMode";
import Page         from "../components/layout/PageContainer";
import ChatBox      from "../components/Chat/ChatBox";
import useDarkMode  from "../hooks/useDarkMode";

export default function SolveMed() {
  const [darkMode, toggleMode] = useDarkMode();

  return (
    <Page>
      <Header />
      <ToggleMode darkMode={darkMode} onToggle={toggleMode} />

      <p className="subtitle">
        Enter your medical question: our AI system analyzes it, consults specialized
        models, and delivers a complete, fast, and reliable answer.
      </p>

      <ChatBox />

      <footer className="demo-note">
        <p>
          SOLVE-Med’s answers are provided for informational purposes only and
          do not constitute medical advice. Always consult a qualified
          healthcare professional for diagnosis and treatment.
        </p>
      </footer>
    </Page>
  );
}
