import { useEffect, useState } from "react";

export default function useDarkMode(initial = false) {
  const [darkMode, setDarkMode] = useState(initial);

  useEffect(() => {
    document.body.classList.toggle("dark", darkMode);
  }, [darkMode]);

  return [darkMode, () => setDarkMode(v => !v)];
}
