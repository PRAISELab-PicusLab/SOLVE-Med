import { useState } from "react";
import { translate } from "../api/translateService";

export default function useTranslation() {
  const [loading, setLoading] = useState(false);
  const [error,   setError]   = useState("");

  async function run(text, direction) {
    setLoading(true); setError("");
    try   { return await translate(text, direction); }
    catch (e) { setError(e.message); return null; }
    finally { setLoading(false); }
  }

  return { loading, error, run };
}
