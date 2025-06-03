export default function Bubble({ children, user = false, loading = false }) {
    const cls = `bubble ${user ? "user-bubble" : ""} ${loading ? "loading-bubble" : ""}`;
    return <div className={cls}>{children}</div>;
  }
  