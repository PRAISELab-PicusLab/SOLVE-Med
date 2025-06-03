import { BrowserRouter, Routes, Route } from "react-router-dom";
import { useState } from "react";

import Sidebar   from "./components/Sidebar";
import SolveMed  from "./pages/SolveMed";
import Experts   from "./pages/Experts";
import TestPage  from "./pages/Test";

export default function App() {
  const [open, setOpen] = useState(false);

  return (
    <BrowserRouter>
      {/* Hamburger */}
      <button className="hamburger" onClick={() => setOpen(true)}>☰</button>

      {/* Sidebar */}
      <Sidebar open={open} onClose={() => setOpen(false)} />

      {/* Route outlet */}
      <Routes>
        <Route path="/"         element={<SolveMed />} />
        <Route path="/experts"  element={<Experts />} />
        <Route path="/test"     element={<TestPage />} />
      </Routes>
    </BrowserRouter>
  );
}
