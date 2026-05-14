#!/bin/bash
set -euo pipefail

CHAPTER_ID="${1:-cyclical_movement}"
MODE="${2:-hybrid}"

python scripts/verify_section.py                                    \
  --chapter-id "${CHAPTER_ID}"                                      \
  --retrieval-mode "${MODE}"                                        \
  --draft "data/${CHAPTER_ID}/${MODE}/draft_section.md"             \
  --evidence "data/${CHAPTER_ID}/${MODE}/normalized_evidence.json"  \
  --plan "data/${CHAPTER_ID}/${MODE}/section_plan.json"             \
  --report "data/${CHAPTER_ID}/${MODE}/verification.md"             \
  --csv "data/${CHAPTER_ID}/${MODE}/verification.csv"               \
  --manifest "data/${CHAPTER_ID}/${MODE}/verification_manifest.json"
