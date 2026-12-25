"""Offline tests: no API keys or model downloads needed."""

from langchain_core.embeddings import Embeddings
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda
from pydub import AudioSegment
from pydub.generators import Sine

from app.services import chat, transcriber


class FakeEmbeddings(Embeddings):
    def embed_documents(self, texts):
        return [[1.0, float(len(t) % 7)] for t in texts]

    def embed_query(self, text):
        return [1.0, 1.0]


def seg(start, text):
    return {"start": start, "end": start + 5, "text": text}


def test_windows_keep_every_segment():
    segments = [seg(i * 5, f"line {i} " + "x" * 200) for i in range(7)]
    text = "".join(d.page_content for d in chat.windows(segments))
    assert all(f"line {i} " in text for i in range(7))
    assert len(chat.windows([seg(0, "short")])) == 1


def test_meetings_stay_separate(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(chat, "DB_DIR", str(tmp_path))
    monkeypatch.setattr(chat, "get_embeddings", FakeEmbeddings)
    monkeypatch.setattr(chat, "get_llm", lambda: RunnableLambda(
        lambda p: (seen.append(p.to_string()), AIMessage(content="ok"))[1]))
    first = chat.index_meeting([seg(0, "apples only")])
    chat.index_meeting([seg(0, "bananas only")])
    assert chat.ask(first, "what?")["answer"] == "ok"
    assert "apples" in seen[0] and "bananas" not in seen[0]


def test_cuts_happen_in_silence():
    tone = Sine(440).to_audio_segment(duration=10_000)
    audio = tone + AudioSegment.silent(600) + tone
    pieces = transcriber.quiet_cuts(audio)
    assert 10_000 <= pieces[0][1] <= 10_600
    assert pieces[0][0] == 0 and pieces[-1][1] == len(audio)
    assert all(end - start <= 12_100 for start, end in pieces)


def test_citations_use_one_format():
    assert chat.tidy_citations("A【07:18‑07:31】【08:19‑08:34】.") == "A[07:18][08:19]."
    assert chat.tidy_citations("B [01:00, 02:00]") == "B [01:00][02:00]"
