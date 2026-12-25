"""Manual check: python try_insights.py [transcript.txt]"""

import json
import sys
from pathlib import Path

from app.services.insights import analyse

SAMPLE = (
    "Mara: The beta ships on Friday. We lock the copy on Wednesday. "
    "Dana: I will send three venue options tonight. "
    "Mara: Good. Who is going to tell the beta users?"
)

text = Path(sys.argv[1]).read_text(encoding="utf-8") if len(sys.argv) > 1 else SAMPLE
print(json.dumps(analyse(text), indent=2, ensure_ascii=False))
