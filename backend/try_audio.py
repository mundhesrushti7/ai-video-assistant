"""Manual check: python try_audio.py "<YouTube link or file path>" """

import sys
import tempfile
from pathlib import Path

from app.services.audio import process_input

if len(sys.argv) != 2:
    sys.exit('Usage: python try_audio.py "<YouTube link or file path>"')

# The temporary folder and everything in it is deleted afterwards.
with tempfile.TemporaryDirectory() as folder:
    chunks = process_input(sys.argv[1], Path(folder))
    for chunk in chunks:
        print(f"{chunk.name}: {chunk.stat().st_size / 1_000_000:.1f} MB")
    print(f"OK - {len(chunks)} chunk(s)")
