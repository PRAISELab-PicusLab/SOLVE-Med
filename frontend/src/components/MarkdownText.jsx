import ReactMarkdown from "react-markdown";
import remarkGfm     from "remark-gfm";

/**
 * @param {string} children
 */
export default function MarkdownText({ children }) {
  return (
    <ReactMarkdown
      remarkPlugins={[remarkGfm]}
      components={{
        strong: ({node, ...props}) => <strong {...props} />,
        em:     ({node, ...props}) => <em {...props} />,
        p:      ({node, ...props}) => <p {...props} style={{margin: "0 0 0.75rem"}} />,
      }}
    >
      {children}
    </ReactMarkdown>
  );
}
