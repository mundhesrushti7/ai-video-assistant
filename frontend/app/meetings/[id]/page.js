"use client";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { api } from "../../../lib/api";

const STEPS = [["Extracting audio", 5], ["Transcribing", 20],
  ["Writing summary and actions", 70], ["Preparing chat", 90]];

export default function Meeting() {
  const { id } = useParams();
  const [meeting, setMeeting] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let timer, active = true;
    setMeeting(null);
    async function poll() {
      try {
        const data = await api(`/meetings/${id}`);
        if (!active) return;
        setMeeting(data);
        setError("");
        if (["done", "failed"].includes(data.status)) return;
      } catch (e) {
        if (active) setError(e.message);
      }
      if (active) timer = setTimeout(poll, 3000);
    }
    poll();
    return () => { active = false; clearTimeout(timer); };
  }, [id]);

  if (!meeting) return <div className="center"><p role="status">{error || "Loading…"}</p></div>;

  if (meeting.status === "done") {
    return (
      <div className="center">
        <h1>{meeting.title}</h1>
        <section className="glass card">
          <h2>Summary</h2>
          <ul>{meeting.result.summary.map((line, i) => <li key={i}>{line}</li>)}</ul>
          <p className="muted">Transcript, actions and chat arrive in stage 8.</p>
        </section>
      </div>
    );
  }

  const failed = meeting.status === "failed";
  return (
    <div className="center">
      <h1>{failed ? "Analysis failed" : "Analysing your meeting"}</h1>
      <section className="glass card">
        {failed ? <p role="alert" className="error">{meeting.error}</p> : (
          <>
            <p role="status">{error || meeting.step}</p>
            <progress max="100" value={meeting.progress} aria-label="Analysis progress" />
            {STEPS.map(([name, start], i) => {
              const next = STEPS[i + 1]?.[1] ?? 100;
              const state = meeting.progress >= next ? "Done ✓"
                : meeting.status === "processing" && meeting.progress >= start ? "In progress" : "Waiting";
              return <div key={name} className="step"><span>{name}</span><span className="muted">{state}</span></div>;
            })}
          </>
        )}
      </section>
    </div>
  );
}
