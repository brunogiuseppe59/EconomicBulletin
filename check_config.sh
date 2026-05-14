#!/bin/bash
python - <<'PY'
import json
from pathlib import Path
from collections import Counter

chapter = "price_developments"

manifest_path = Path(f"chapters/{chapter}/config/source_manifest.json")
retrieval_path = Path(f"chapters/{chapter}/config/retrieval_config.json")

manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
retrieval = json.loads(retrieval_path.read_text(encoding="utf-8"))

items = manifest if isinstance(manifest, list) else manifest.get("items", [])

manifest_categories = {
    x.get("category")
    for x in items
    if isinstance(x, dict) and x.get("category")
}

config_categories = set(
    retrieval.get("normalization", {}).get("preferred_categories", [])
)

print("manifest categories:", sorted(manifest_categories))
print("config categories:", sorted(config_categories))

missing_in_config = manifest_categories - config_categories
unused_in_manifest = config_categories - manifest_categories

print("missing_in_config:", sorted(missing_in_config))
print("unused_in_manifest:", sorted(unused_in_manifest))

manifest_paragraphs = Counter(
    x.get("paragraph_id", "<missing>")
    for x in items
    if isinstance(x, dict)
)

config_paragraphs = set(retrieval.get("paragraph_blocks", {}).keys())

print("manifest paragraphs:", dict(manifest_paragraphs))
print("config paragraphs:", sorted(config_paragraphs))
PY
