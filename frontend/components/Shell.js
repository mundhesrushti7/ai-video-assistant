"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { api } from "../lib/api";

export default function Shell({ children }) {
  const path = usePathname();
  const [meetings, setMeetings] = useState([]);
  const [open, setOpen] = useState(true);

  useEffect(() => {
    try { setOpen(localStorage.getItem("sidebar") !== "closed"); } catch {}
  }, []);

  function toggleSidebar() {
    setOpen(!open);
    try { localStorage.setItem("sidebar", open ? "closed" : "open"); } catch {}
  }

  useEffect(() => {
    const load = () => api("/meetings").then(setMeetings).catch(() => {});
    load();
    window.addEventListener("meetings-changed", load);
    return () => window.removeEventListener("meetings-changed", load);
  }, [path]);

  function toggleTheme() {
    const root = document.documentElement;
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    try { localStorage.setItem("theme", root.dataset.theme); } catch {}
  }

  return (
    <div className={`shell ${open ? "" : "closed"}`}>
      <nav className="glass sidebar">
        <strong className="brand">Recap AI</strong>
        <Link href="/" className="button primary">+ New analysis</Link>
        <p className="muted">Recent meetings</p>
        {meetings.map((m) => (
          <Link key={m.id} href={`/meetings/${m.id}`}
            className={`item ${path === `/meetings/${m.id}` ? "active" : ""}`}>
            {m.title}
          </Link>
        ))}
      </nav>
      <div className="content">
        <button className="button theme menu" onClick={toggleSidebar} aria-expanded={open}
          aria-label={open ? "Hide sidebar" : "Show sidebar"} title={open ? "Hide sidebar" : "Show sidebar"}>
          {open ? "«" : "»"}
        </button>
        <header className="topbar">
          <button className="button theme" onClick={toggleTheme}
            aria-label="Switch light or dark mode" title="Switch light or dark mode">◐</button>
        </header>
        <main>{children}</main>
      </div>
    </div>
  );
}
