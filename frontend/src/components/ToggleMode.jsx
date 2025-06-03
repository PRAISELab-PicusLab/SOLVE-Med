export default function ToggleMode({ darkMode, onToggle }) {
    return (
      <div className="toggle-mode">
        <button onClick={onToggle}>
          {darkMode ? "☀️ Light" : "🌙 Dark"}
        </button>
      </div>
    );
  }
  