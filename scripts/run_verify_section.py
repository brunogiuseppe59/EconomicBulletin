#!/bin/bash
python scripts/verify_section.py                                       \
  --chapter-id cyclical_movement                                       \
  --retrieval-mode hybrid                                              \
  --draft data/cyclical_movement/hybrid/draft_section.md               \
  --evidence data/cyclical_movement/hybrid/normalized_evidence.json    \
  --plan data/cyclical_movement/hybrid/section_plan.json               \
  --report data/cyclical_movement/hybrid/verification.md               \
  --csv data/cyclical_movement/hybrid/verification.csv                 \
  --manifest data/cyclical_movement/hybrid/verification_manifest.json
