import Message from "./Message";

export default function MessageList({ items }) {
  return (
    <div className="chat">
      {items.map((m, i) => (
        <Message key={i} {...m} />
      ))}
    </div>
  );
}
