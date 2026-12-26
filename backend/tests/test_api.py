"""API tests with the slow and paid parts replaced."""

import pytest
from fastapi.testclient import TestClient

from app import db, main, pipeline


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    monkeypatch.setattr(pipeline.worker, "submit", lambda job, *args: job(*args))
    monkeypatch.setattr(pipeline.audio, "process_input", lambda *a: ["chunk"])
    monkeypatch.setattr(pipeline.transcriber, "transcribe",
                        lambda *a, **k: [{"start": 0, "end": 2, "text": "hello"}])
    monkeypatch.setattr(pipeline.insights, "analyse",
                        lambda text: {"title": "Demo", "summary": ["hi"]})
    monkeypatch.setattr(pipeline.chat, "index_meeting", lambda *a: None)
    monkeypatch.setattr(main.chat, "ask", lambda *a, **k: {"answer": "yes", "sources": [0]})
    monkeypatch.setattr(main.chat, "delete_meeting", lambda *a: None)
    with TestClient(main.app) as test_client:
        yield test_client


def test_upload_chat_and_delete(client):
    response = client.post("/api/meetings", files={"file": ("talk.mp3", b"data")})
    assert response.status_code == 202
    url = f"/api/meetings/{response.json()['id']}"
    assert client.get(url).json()["status"] == "done"
    assert client.get(url + "/media").content == b"data"
    assert client.post(url + "/chat", json={"question": "ok?"}).json()["answer"] == "yes"
    assert client.get(url).json()["chat"] == [["ok?", "yes"]]
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404


def test_bad_input_is_rejected(client):
    post = lambda **kwargs: client.post("/api/meetings", **kwargs).status_code
    assert post(data={"url": "http://localhost/secret"}) == 400
    assert post(data={"url": "C:/Windows/file.mp4"}) == 400
    assert post(files={"file": ("virus.exe", b"x")}) == 400
    assert post(data={}) == 400


def test_failure_is_reported(client, monkeypatch):
    def fail(*args):
        raise ValueError("No speech found in this audio.")

    monkeypatch.setattr(pipeline.audio, "process_input", fail)
    meeting_id = client.post("/api/meetings", data={"url": "https://youtu.be/abc"}).json()["id"]
    meeting = client.get(f"/api/meetings/{meeting_id}").json()
    assert meeting["status"] == "failed" and "No speech" in meeting["error"]


def test_password_protects_the_api(client, monkeypatch):
    monkeypatch.setenv("APP_PASSWORD", "s3cret")
    headers = {"X-App-Password": "s3cret"}
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/meetings").status_code == 401
    assert client.get("/api/meetings", headers=headers).status_code == 200
    made = client.post("/api/meetings", headers=headers, files={"file": ("a.mp3", b"data")})
    url = f"/api/meetings/{made.json()['id']}"
    key = client.get(url, headers=headers).json()["media_key"]
    assert client.get(url + "/media").status_code == 401
    assert client.get(url + f"/media?key={key}").content == b"data"


def test_tunnel_without_password_is_refused(client, monkeypatch):
    monkeypatch.delenv("APP_PASSWORD", raising=False)
    response = client.get("/api/meetings", headers={"X-Forwarded-For": "1.2.3.4"})
    assert response.status_code == 503
