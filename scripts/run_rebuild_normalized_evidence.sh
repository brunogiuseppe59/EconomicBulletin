#!/bin/bash
python scripts/rebuild_normalized_evidence.py                    \
  --chapter-id cyclical_movement                                 \
  --retrieval-mode hybrid                                        \
  --input data/cyclical_movement/hybrid/normalized_evidence.json \
  --output data/cyclical_movement/hybrid/normalized_evidence.canonical.json


