"use client";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import Results from "../../../components/Results";
import { api } from "../../../lib/api";

const STEPS = [["Extracting audio", 5], ["Transcribing", 20],
  ["Writing summary and actions", 70], ["Preparing chat", 90]];

export default function Meeting() {
  const { id } = useParams();
  const [meeting, setMeeting] = useState(null);
  const [error, setError] = useState("");
  const [seconds, setSeconds] = useState(0);

  useEffect(() => {
    setSeconds(0);
    const tick = setInterval(() => setSeconds((s) => s + 1), 1000);
    return () => clearInterval(tick);
  }, [id]);

  useEffect(() => {
    let timer, active = true;
    setMeeting(null);
    async function poll() {
      try {
        const data = await api(`/meetings/${id}`, {
          cache: "no-store",
          signal: AbortSignal.timeout(8000), // a stuck request must not stop the updates
        });
        if (!active) return;
        setMeeting(data);
        setError("");
        if (["done", "failed"].includes(data.status)) {
          window.dispatchEvent(new Event("meetings-changed")); // refresh sidebar titles
          return;
        }
      } catch (e) {
        if (active) setError(e.message);
      }
      if (active) timer = setTimeout(poll, 3000);
    }
    poll();
    return () => { active = false; clearTimeout(timer); };
  }, [id]);

  if (!meeting) return <div className="center"><p role="status">{error || "Loading…"}</p></div>;

  if (meeting.status === "done") return <Results key={meeting.id} meeting={meeting} />;

  const failed = meeting.status === "failed";
  return (
    <div className="center">
      <h1>{failed ? "Analysis failed" : "Analysing your meeting"}</h1>
      <section className="glass card">
        {failed ? <p role="alert" className="error">{meeting.error}</p> : (
          <>
            <p role="status">{error || meeting.step}</p>
            <div className="bar" role="progressbar" aria-label="Analysis progress"
              aria-valuemin="0" aria-valuemax="100" aria-valuenow={meeting.progress}>
              <div style={{ width: `${Math.max(meeting.progress, 4)}%` }} />
            </div>
            <p className="muted">
              {Math.floor(seconds / 60)}:{String(seconds % 60).padStart(2, "0")} on this screen · long recordings take several minutes
            </p>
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
