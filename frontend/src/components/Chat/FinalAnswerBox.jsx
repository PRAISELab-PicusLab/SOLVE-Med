import MarkdownText from "../MarkdownText";

export default function FinalAnswerBox({ answer }) {
    return (
      <section className="final-answer-box">
        <h3>🤖 Response: </h3>
        <MarkdownText>{answer}</MarkdownText>
      </section>
    );
  }
  