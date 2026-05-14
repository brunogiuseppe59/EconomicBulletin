# Migration note

Timestamp: 20260508_160710

This archive contains the working scripts before restructuring the project into:

- eb_benchmark/
- scripts/
- chapters/
- data/{chapter_id}/{mode}/

The migration script copied, not moved, files from the old flat layout.

Important:
- Original files were not deleted.
- Current working scripts were archived in:
  /home/giuseppe_bruno/graphrag_project/EconomicBulletin/archived_working_scripts/20260508_160710
- Current generated outputs were archived in:
  /home/giuseppe_bruno/graphrag_project/EconomicBulletin/archived_working_outputs/20260508_160710

The current cyclical_movement outputs were staged into:

- data/cyclical_movement/vector/
- data/cyclical_movement/graph/
- data/cyclical_movement/hybrid/
- data/cyclical_movement/history/

Next recommended step:
Refactor one deterministic script first, preferably verify_section.py, into:

- eb_benchmark/marker_verification.py
- scripts/verify_section.py as a thin wrapper
