"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { api } from "../lib/api";
import { Brand, MenuIcon, ThemeIcon } from "./Icons";

export default function Shell({ children }) {
  const path = usePathname();
  const [meetings, setMeetings] = useState([]);
  const [open, setOpen] = useState(true);
  const [locked, setLocked] = useState(false);
  const [password, setPassword] = useState("");

  useEffect(() => {
    const lock = () => setLocked(true);
    window.addEventListener("need-password", lock);
    return () => window.removeEventListener("need-password", lock);
  }, []);

  function unlock() {
    try { localStorage.setItem("password", password.trim()); } catch {}
    window.location.reload();
  }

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
        <Brand />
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
        <div className="lead">
          <button className="button menu" onClick={toggleSidebar} aria-expanded={open}
            aria-label={open ? "Hide sidebar" : "Show sidebar"}>
            {open ? "Hide" : "Menu"} <MenuIcon />
          </button>
          {!open && <Brand />}
        </div>
        <header className="topbar">
          <button className="button theme" onClick={toggleTheme}
            aria-label="Switch light or dark mode" title="Switch light or dark mode"><ThemeIcon /></button>
        </header>
        <main>
          {locked ? (
            <div className="center">
              <section className="glass card">
                <h2>Enter the access password</h2>
                <input type="password" aria-label="Password" value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && unlock()} />
                <button className="button primary" onClick={unlock}>Unlock</button>
              </section>
            </div>
          ) : children}
        </main>
      </div>
    </div>
  );
}
