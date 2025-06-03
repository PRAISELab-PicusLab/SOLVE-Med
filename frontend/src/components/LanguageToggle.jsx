export default function LanguageToggle({ lang, disabled, onToggle }) {
    const isIt = lang === "it";
  
    const flagSrc = isIt
      ? "https://flagcdn.com/w40/it.png" // 🇮🇹
      : "https://flagcdn.com/w40/gb.png"; // 🇬🇧
  
    const altText = isIt ? "Bandiera italiana" : "British flag";
  
    return (
      <button
        type="button"
        className="flag-btn"
        disabled={disabled}
        onClick={onToggle}
        title={altText}
      >
        <img src={flagSrc} alt={altText} width="24" height="16" />
      </button>
    );
  }
  