"use client";
import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { API, api } from "../lib/api";
import { SendIcon } from "./Icons";

const clock = (s) => `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
const youtubeId = (url) => url?.match(/(?:v=|youtu\.be\/|shorts\/|live\/|embed\/)([\w-]{11})/)?.[1];
const TABS = { summary: "Summary", action_items: "Actions", decisions: "Decisions", open_questions: "Questions" };
const line = (x) => typeof x === "string" ? x : `${x.task} (owner: ${x.owner}, deadline: ${x.deadline})`;

export default function Results({ meeting }) {
  const router = useRouter();
  const player = useRef(null);
  const [tab, setTab] = useState("summary");
  const [search, setSearch] = useState("");
  const [chatOpen, setChatOpen] = useState(true);
  const [chat, setChat] = useState(meeting.chat || []);
  const [question, setQuestion] = useState("");
  const [asking, setAsking] = useState(false);
  const [notice, setNotice] = useState("");
  const video = youtubeId(meeting.source);
  const items = meeting.result[tab] || [];

  function seek(seconds) {
    if (!meeting.media) {
      const send = (func, args = []) => player.current?.contentWindow.postMessage(
        JSON.stringify({ event: "command", func, args }), "https://www.youtube.com");
      send("seekTo", [seconds, true]);
      send("playVideo");
    } else {
      player.current.currentTime = seconds;
      player.current.play();
    }
    player.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  // Turns [02:15] in an answer into a button that jumps the video there.
  const linked = (text) => text.split(/(\[\d+:\d{2}\])/).map((part, i) => {
    const match = part.match(/^\[(\d+):(\d{2})\]$/);
    return match ? <button key={i} className="time" onClick={() => seek(+match[1] * 60 + +match[2])}>{part}</button> : part;
  });

  async function ask(text) {
    if (!text.trim() || asking) return;
    setAsking(true);
    setNotice("");
    try {
      const reply = await api(`/meetings/${meeting.id}/chat`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: text }),
      });
      setChat((old) => [...old, [text, reply.answer]]);
      setQuestion("");
    } catch (e) { setNotice(e.message); }
    setAsking(false);
  }

  async function copy() {
    try {
      await navigator.clipboard.writeText(items.map((x) => `- ${line(x)}`).join("\n"));
      setNotice("Copied.");
    } catch { setNotice("Could not copy."); }
  }

  function download() {
    const notes = Object.entries(TABS).map(([key, name]) =>
      `## ${name}\n${(meeting.result[key] || []).map((x) => `- ${line(x)}`).join("\n") || "None"}`);
    const transcript = meeting.segments.map((s) => `[${clock(s.start)}] ${s.text}`).join("\n\n");
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob(
      [`# ${meeting.title}\n\n${notes.join("\n\n")}\n\n## Transcript\n\n${transcript}\n`], { type: "text/markdown" }));
    const name = meeting.title.toLowerCase().replace(/[^\p{L}\p{M}\p{N}]+/gu, "-").replace(/^-|-$/g, "");
    link.download = `${name || "meeting"}-notes-${new Date().toLocaleString("sv").replace(/\D+/g, "-")}.md`;
    link.click();
    URL.revokeObjectURL(link.href);
  }

  async function remove() {
    if (!window.confirm("Delete this meeting?")) return;
    try {
      await api(`/meetings/${meeting.id}`, { method: "DELETE" });
      router.push("/");
    } catch (e) { setNotice(e.message); }
  }

  return (
    <div className="results">
      <div className="column">
        <div className="row head">
          <h1>{meeting.title}</h1>
          <button className="button" onClick={download}>Download notes</button>
          <button className="button" onClick={remove}>Delete</button>
          <button className="button primary" onClick={() => setChatOpen(!chatOpen)} aria-expanded={chatOpen}>✦ Ask AI</button>
        </div>
        <p role="status" className="muted">{notice}</p>
        {meeting.media ? <video ref={player} className="player" controls src={`${API}/api/meetings/${meeting.id}/media?key=${meeting.media_key}`} />
          : video ? <iframe ref={player} className="player" title="Video" allow="autoplay; fullscreen"
              src={`https://www.youtube.com/embed/${video}?enablejsapi=1`} /> : null}
        <section className="card solid">
          <div className="row">
            {Object.entries(TABS).map(([key, name]) => (
              <button key={key} aria-pressed={tab === key} onClick={() => setTab(key)}
                className={`button ${tab === key ? "primary" : ""}`}>
                {name}{key !== "summary" && ` · ${meeting.result[key]?.length || 0}`}
              </button>
            ))}
          </div>
          {items.length ? <ul>{items.map((x, i) => <li key={i}>{line(x)}</li>)}</ul>
            : <p className="muted">None found in this recording.</p>}
          {items.length > 0 && <button className="button fit" onClick={copy}>Copy</button>}
        </section>
        <section className="card solid">
          <h2>Transcript</h2>
          <input aria-label="Search transcript" placeholder="Search transcript" value={search}
            onChange={(e) => setSearch(e.target.value)} />
          <div className="scroll">
            {meeting.segments.filter((s) => s.text.toLowerCase().includes(search.toLowerCase())).map((s) => (
              <div key={s.start} className="segment">
                <button className="time" onClick={() => seek(s.start)}>{clock(s.start)}</button>
                <span>{s.text}</span>
              </div>
            ))}
          </div>
        </section>
      </div>
      {chatOpen && (
        <aside className="glass card chat" aria-label="Ask AI">
          <h2>✦ Ask AI</h2>
          <div className="scroll messages" aria-live="polite">
            {!chat.length && ["What is this about?", "What did we decide?", "List the action items"].map((q) => (
              <button key={q} className="button" disabled={asking} onClick={() => ask(q)}>{q}</button>
            ))}
            {chat.map(([q, a], i) => (
              <div key={i} className="turn">
                <p className="bubble mine">{q}</p>
                <p className="bubble">{linked(a)}</p>
              </div>
            ))}
            {asking && <p className="muted">Thinking…</p>}
          </div>
          <div className="row nowrap">
            <input aria-label="Your question" placeholder="Ask about this meeting" value={question} maxLength={1000}
              onChange={(e) => setQuestion(e.target.value)} onKeyDown={(e) => e.key === "Enter" && ask(question)} />
            <button className="button primary send" aria-label="Send" disabled={asking} onClick={() => ask(question)}><SendIcon /></button>
          </div>
        </aside>
      )}
    </div>
  );
}
