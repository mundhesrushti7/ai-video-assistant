"""Manual check: python try_transcribe.py "<link or file>" [english|hinglish]"""

import sys
import tempfile
from pathlib import Path

from app.services.audio import process_input
from app.services.transcriber import transcribe

if len(sys.argv) not in (2, 3):
    sys.exit('Usage: python try_transcribe.py "<link or file>" [english|hinglish]')

language = sys.argv[2] if len(sys.argv) == 3 else "english"

with tempfile.TemporaryDirectory() as folder:
    segments = transcribe(process_input(sys.argv[1], Path(folder)), language)

for s in segments[:10]:
    minutes, seconds = divmod(int(s["start"]), 60)
    print(f"[{minutes:02}:{seconds:02}] {s['text']}")
print(f"OK - {len(segments)} segment(s)")
