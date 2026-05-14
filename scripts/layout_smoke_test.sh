#!/bin/bash
echo "IDs used in draft:"
grep -o "E[0-9]\{4\}" data/cyclical_movement/hybrid/draft_section.md | sort -u

echo
echo "IDs available in canonical normalized evidence:"
python - <<'PY'
import json
from pathlib import Path

path = Path("data/cyclical_movement/hybrid/normalized_evidence.canonical.json")
data = json.loads(path.read_text(encoding="utf-8"))

ids = [item["evidence_id"] for item in data["items"]]
print("\n".join(ids))
PY
