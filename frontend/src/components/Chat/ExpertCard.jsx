import MarkdownText from "../MarkdownText";

export default function ExpertCard({ label, text, mini = false }) {
    const cls = `expert-card ${mini ? "mini" : ""}`;
    return (
      <article className={cls}>
        <h5>{label}</h5>
        <MarkdownText>{text}</MarkdownText>
      </article>
    );
  }
  