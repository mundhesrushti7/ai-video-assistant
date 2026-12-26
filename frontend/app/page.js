"use client";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Brand } from "../components/Icons";
import { upload } from "../lib/api";

export default function Upload() {
  const router = useRouter();
  const [file, setFile] = useState(null);
  const [url, setUrl] = useState("");
  const [language, setLanguage] = useState("english");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [percent, setPercent] = useState(0);

  async function analyse() {
    if (!file && !url.trim()) return setError("Add a file or a YouTube link.");
    const body = new FormData();
    body.append("language", language);
    if (file) body.append("file", file);
    else body.append("url", url);
    setBusy(true);
    setError("");
    setPercent(0);
    try {
      const { id } = await upload("/meetings", body, setPercent);
      router.push(`/meetings/${id}`);
    } catch (e) {
      setError(e.message);
      setBusy(false);
    }
  }

  return (
    <div className="center">
      <header className="hero">
        <Brand big />
        <h1>Every meeting, <span className="mark">in a nutshell.</span></h1>
        <p className="muted">Transcripts, action items and answers from your recordings.</p>
      </header>
      <section className="glass card">
        <label className="drop" onDragOver={(e) => e.preventDefault()}
          onDrop={(e) => { e.preventDefault(); setFile(e.dataTransfer.files[0] || null); }}>
          <h2>{file ? file.name : "Drop a video or audio file"}</h2>
          <p className="muted">Zoom, Meet, Teams or phone recordings · up to 500 MB and 2 hours</p>
          <input type="file" accept="audio/*,video/*,.mkv" className="hidden"
            onChange={(e) => setFile(e.target.files[0] || null)} />
        </label>
        {file && <button className="button" onClick={() => setFile(null)}>Remove file</button>}
        <label htmlFor="url">Or paste a YouTube link</label>
        <input id="url" value={url} disabled={!!file} onChange={(e) => setUrl(e.target.value)}
          placeholder="https://youtube.com/watch?v=…" />
        <p>Spoken language</p>
        <div className="row">
          {[["english", "English only"], ["hinglish", "Hindi + English"]].map(([value, label]) => (
            <button key={value} aria-pressed={language === value} onClick={() => setLanguage(value)}
              className={`button ${language === value ? "primary" : ""}`}>{label}</button>
          ))}
        </div>
        {error && <p role="alert" className="error">{error}</p>}
        <button className="button primary" disabled={busy} onClick={analyse}>
          {!busy ? "Analyse meeting" : !file ? "Starting…"
            : percent < 100 ? `Uploading… ${percent}%` : "Saving file…"}
        </button>
      </section>
    </div>
  );
}
