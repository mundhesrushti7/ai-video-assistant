"""Manual check: python try_chat.py "<link or file>" [english|hinglish]"""

import sys
import tempfile
from pathlib import Path

from app.services.audio import process_input
from app.services.chat import ask, index_meeting
from app.services.transcriber import transcribe

if len(sys.argv) not in (2, 3):
    sys.exit('Usage: python try_chat.py "<link or file>" [english|hinglish]')
language = sys.argv[2] if len(sys.argv) == 3 else "english"

with tempfile.TemporaryDirectory() as folder:
    segments = transcribe(process_input(sys.argv[1], Path(folder)), language)
meeting_id = index_meeting(segments)

history = []
while (question := input("\nYou (or 'exit'): ").strip()) not in ("exit", ""):
    answer = ask(meeting_id, question, history)["answer"]
    history.append((question, answer))
    print(f"AI: {answer}")
