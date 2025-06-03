import { Link, useLocation } from "react-router-dom";

export default function Sidebar({ open, onClose }) {
  const { pathname } = useLocation();

  return (
    <>
      <div
        className={`overlay ${open ? "show" : ""}`}
        onClick={onClose}
      />

      <nav className={`sidebar ${open ? "open" : ""}`}>
        <button className="close-btn" onClick={onClose}>×</button>

        <ul>
          <li className={pathname === "/"         ? "active" : ""}>
            <Link to="/" onClick={onClose}>🩺 SOLVE-Med</Link>
          </li>
          <li className={pathname === "/experts" ? "active" : ""}>
            <Link to="/experts" onClick={onClose}>💬 Ask a specialist</Link>
          </li>
          <li className={pathname === "/test"    ? "active" : ""}>
            <Link to="/test" onClick={onClose}>🧪 Test area</Link>
          </li>
        </ul>
      </nav>
    </>
  );
}
