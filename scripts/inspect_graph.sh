python - <<'PY'
import json
from pathlib import Path

path = Path("data/cyclical_movement/runs/2026_5_11/graph/section_plan.json")
data = json.loads(path.read_text(encoding="utf-8"))

print(json.dumps(data.get("summary", {}), indent=2, ensure_ascii=False))

# Also print top-level keys
print("\nTop-level keys:", list(data.keys()))
PY
