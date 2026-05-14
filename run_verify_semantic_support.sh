#!/bin/bash 
LATEST_RUN="$(find data/cyclical_movement/runs -mindepth 1 -maxdepth 1 -type d | sort | tail -1)"

echo "${LATEST_RUN}"
for MODE in vector graph hybrid; do
  echo "============================================================"
  echo "Semantic verification: ${MODE}"
  echo "============================================================"

  python scripts/verify_semantic_support.py \
    --chapter-id cyclical_movement \
    --retrieval-mode "${MODE}" \
    --draft "${LATEST_RUN}/${MODE}/draft_section.md" \
    --evidence "${LATEST_RUN}/${MODE}/normalized_evidence.json" \
    --output-md "${LATEST_RUN}/${MODE}/semantic_verification.md" \
    --output-csv "${LATEST_RUN}/${MODE}/semantic_verification.csv" \
    --output-json "${LATEST_RUN}/${MODE}/semantic_verification.json" \
    --model gemma4:31b-it-q8_0                                       \
    --temperature 0 \
    --top-p 1 \
    --repeat-penalty 1.05
done

