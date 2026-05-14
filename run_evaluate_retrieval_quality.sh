#!/bin/bash
LATEST_RUN="$(find data/cyclical_movement/runs -mindepth 1 -maxdepth 1 -type d | sort | tail -1)"
python scripts/evaluate_retrieval_quality.py                        \
  --chapter-id cyclical_movement                                    \
  --retrieval-mode hybrid                                           \
  --draft "${LATEST_RUN}/hybrid/draft_section.md"                   \
  --evidence "${LATEST_RUN}/hybrid/normalized_evidence.json"        \
  --plan "${LATEST_RUN}/hybrid/section_plan.json"                   \
  --verification-manifest "${LATEST_RUN}/hybrid/verification_manifest.json" \
  --semantic-json "${LATEST_RUN}/hybrid/semantic_verification.json"         \
  --output-json "${LATEST_RUN}/hybrid/retrieval_quality_metrics.json"       \
  --output-csv "${LATEST_RUN}/hybrid/retrieval_quality_metrics.csv"         \
  --output-md "${LATEST_RUN}/hybrid/retrieval_quality_metrics.md"           \
  --keyword GDP                                                             \
  --keyword growth                                                          \
  --keyword consumption                                                     \
  --keyword investment                                                      \
  --keyword industrial-production                                           \
  --keyword exports                                                         \
  --keyword imports                                                         \
  --keyword confidence                                                      \
  --keyword demand                                                          \
  --keyword services                                                        \
  --keyword industry
