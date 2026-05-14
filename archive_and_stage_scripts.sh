#!/usr/bin/env bash
set -euo pipefail

# ---------------------------------------------------------------------
# archive_and_stage_scripts.sh
#
# Purpose:
# 1. Archive the current working Economic Bulletin pipeline scripts.
# 2. Copy the current scripts into the new project structure.
# 3. Preserve the old working layout until the refactor is complete.
#
# This script is conservative:
# - it does NOT delete anything;
# - it does NOT overwrite archived backups;
# - it copies files into scripts/ and chapters/ only if the source exists;
# - it creates timestamped archive folders.
#
# Usage:
#   chmod +x archive_and_stage_scripts.sh
#   ./archive_and_stage_scripts.sh
#
# Or from outside the project root:
#   ./archive_and_stage_scripts.sh /path/to/EconomicBulletin_pipeline3
# ---------------------------------------------------------------------

PROJECT_ROOT="${1:-.}"
PROJECT_ROOT="$(cd "${PROJECT_ROOT}" && pwd)"

TIMESTAMP="$(date +"%Y%m%d_%H%M%S")"

ARCHIVE_ROOT="${PROJECT_ROOT}/archived_working_scripts/${TIMESTAMP}"
ARCHIVE_OUTPUTS_ROOT="${PROJECT_ROOT}/archived_working_outputs/${TIMESTAMP}"

echo "Project root: ${PROJECT_ROOT}"
echo "Script archive: ${ARCHIVE_ROOT}"
echo "Output archive: ${ARCHIVE_OUTPUTS_ROOT}"
echo

mkdir -p "${ARCHIVE_ROOT}"
mkdir -p "${ARCHIVE_OUTPUTS_ROOT}"

# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------

copy_if_exists() {
  local src="$1"
  local dst="$2"

  if [ -f "$src" ]; then
    mkdir -p "$(dirname "$dst")"
    cp "$src" "$dst"
    echo "Copied: $src -> $dst"
  else
    echo "Missing, skipped: $src"
  fi
}

copy_dir_if_exists() {
  local src="$1"
  local dst="$2"

  if [ -d "$src" ]; then
    mkdir -p "$(dirname "$dst")"
    cp -R "$src" "$dst"
    echo "Copied directory: $src -> $dst"
  else
    echo "Missing directory, skipped: $src"
  fi
}

archive_script_if_exists() {
  local filename="$1"

  if [ -f "${PROJECT_ROOT}/${filename}" ]; then
    cp "${PROJECT_ROOT}/${filename}" "${ARCHIVE_ROOT}/${filename}"
    echo "Archived script: ${filename}"
  else
    echo "Missing script, skipped archive: ${filename}"
  fi
}

stage_script_if_exists() {
  local filename="$1"

  if [ -f "${PROJECT_ROOT}/${filename}" ]; then
    cp "${PROJECT_ROOT}/${filename}" "${PROJECT_ROOT}/scripts/${filename}"
    echo "Staged script: ${filename} -> scripts/${filename}"
  else
    echo "Missing script, skipped staging: ${filename}"
  fi
}

# ---------------------------------------------------------------------
# 1. Archive current working scripts from project root
# ---------------------------------------------------------------------

echo "============================================================"
echo "Archiving current working scripts"
echo "============================================================"

CURRENT_SCRIPTS=(
  "build_source_manifest.py"
  "retrieve_history.py"
  "collect_evidence.py"
  "collect_from_neo4j.py"
  "normalize_evidence.py"
  "plan_section.py"
  "draft_section.py"
  "verify_section.py"
  "verify_semantic_support.py"
  "build_benchmark_comparison.py"
  "run_verify_all.sh"
  "run_semantic_verify_all.sh"
  "run_draft_all.sh"
  "run_collect_all.sh"
)

for SCRIPT in "${CURRENT_SCRIPTS[@]}"; do
  archive_script_if_exists "$SCRIPT"
done

# Archive common local config/rules files if present.
echo
echo "============================================================"
echo "Archiving current config/rules directories if present"
echo "============================================================"

copy_dir_if_exists "${PROJECT_ROOT}/config" "${ARCHIVE_ROOT}/config"
copy_dir_if_exists "${PROJECT_ROOT}/configs" "${ARCHIVE_ROOT}/configs"
copy_dir_if_exists "${PROJECT_ROOT}/rules" "${ARCHIVE_ROOT}/rules"

# Archive relevant Python package/source directories if present.
copy_dir_if_exists "${PROJECT_ROOT}/src" "${ARCHIVE_ROOT}/src"

# ---------------------------------------------------------------------
# 2. Archive current generated outputs
# ---------------------------------------------------------------------

echo
echo "============================================================"
echo "Archiving current generated outputs"
echo "============================================================"

# Archive flat data directory if it exists.
# This captures the current cyclical_movement benchmark outputs.
copy_dir_if_exists "${PROJECT_ROOT}/data" "${ARCHIVE_OUTPUTS_ROOT}/data"

# Archive editorial output if present.
copy_dir_if_exists "${PROJECT_ROOT}/editorial" "${ARCHIVE_OUTPUTS_ROOT}/editorial"

# Archive audits if present.
copy_dir_if_exists "${PROJECT_ROOT}/audits" "${ARCHIVE_OUTPUTS_ROOT}/audits"

# ---------------------------------------------------------------------
# 3. Stage generic scripts into scripts/
# ---------------------------------------------------------------------

echo
echo "============================================================"
echo "Staging generic scripts into scripts/"
echo "============================================================"

mkdir -p "${PROJECT_ROOT}/scripts"

GENERIC_SCRIPTS=(
  "retrieve_history.py"
  "collect_evidence.py"
  "collect_from_neo4j.py"
  "normalize_evidence.py"
  "plan_section.py"
  "draft_section.py"
  "verify_section.py"
  "verify_semantic_support.py"
  "build_benchmark_comparison.py"
)

for SCRIPT in "${GENERIC_SCRIPTS[@]}"; do
  stage_script_if_exists "$SCRIPT"
done

# ---------------------------------------------------------------------
# 4. Stage chapter-local source manifest builder
# ---------------------------------------------------------------------

echo
echo "============================================================"
echo "Staging chapter-local source manifest builder"
echo "============================================================"

# Current build_source_manifest.py is assumed to be for cyclical_movement.
# We copy it into chapters/cyclical_movement/build_source_manifest.py.
copy_if_exists \
  "${PROJECT_ROOT}/build_source_manifest.py" \
  "${PROJECT_ROOT}/chapters/cyclical_movement/build_source_manifest.py"

# If a current source manifest exists in config/source_manifest.json, copy it.
copy_if_exists \
  "${PROJECT_ROOT}/config/source_manifest.json" \
  "${PROJECT_ROOT}/chapters/cyclical_movement/config/source_manifest.json"

# Also support the case where it already lived under configs/.
copy_if_exists \
  "${PROJECT_ROOT}/configs/source_manifest.json" \
  "${PROJECT_ROOT}/chapters/cyclical_movement/config/source_manifest.json"

# ---------------------------------------------------------------------
# 5. Stage current flat data outputs into new chapter/mode layout
# ---------------------------------------------------------------------

echo
echo "============================================================"
echo "Staging current cyclical_movement outputs into new data layout"
echo "============================================================"

CHAPTER_ID="cyclical_movement"

mkdir -p "${PROJECT_ROOT}/data/${CHAPTER_ID}/vector"
mkdir -p "${PROJECT_ROOT}/data/${CHAPTER_ID}/graph"
mkdir -p "${PROJECT_ROOT}/data/${CHAPTER_ID}/hybrid"
mkdir -p "${PROJECT_ROOT}/data/${CHAPTER_ID}/history"

# Vector outputs
copy_if_exists "${PROJECT_ROOT}/data/current_evidence_vector.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/vector/current_evidence.json"

copy_if_exists "${PROJECT_ROOT}/data/normalized_evidence_vector.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/vector/normalized_evidence.json"

copy_if_exists "${PROJECT_ROOT}/data/normalized_evidence_vector_report.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/vector/normalized_evidence_report.md"

copy_if_exists "${PROJECT_ROOT}/data/section_plan_vector.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/vector/section_plan.json"

copy_if_exists "${PROJECT_ROOT}/data/section_plan_vector.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/vector/section_plan.md"

copy_if_exists "${PROJECT_ROOT}/data/draft_section_vector.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/vector/draft_section.md"

copy_if_exists "${PROJECT_ROOT}/data/draft_prompt_vector.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/vector/draft_prompt.md"

copy_if_exists "${PROJECT_ROOT}/data/draft_manifest_vector.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/vector/draft_manifest.json"

copy_if_exists "${PROJECT_ROOT}/data/verification_vector.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/vector/verification.md"

copy_if_exists "${PROJECT_ROOT}/data/verification_vector.csv" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/vector/verification.csv"

copy_if_exists "${PROJECT_ROOT}/data/verification_manifest_vector.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/vector/verification_manifest.json"

copy_if_exists "${PROJECT_ROOT}/data/semantic_verification_vector.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/vector/semantic_verification.md"

copy_if_exists "${PROJECT_ROOT}/data/semantic_verification_vector.csv" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/vector/semantic_verification.csv"

copy_if_exists "${PROJECT_ROOT}/data/semantic_verification_vector.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/vector/semantic_verification.json"

# Graph outputs
copy_if_exists "${PROJECT_ROOT}/data/current_evidence_graph.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/graph/current_evidence.json"

copy_if_exists "${PROJECT_ROOT}/data/normalized_evidence_graph.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/graph/normalized_evidence.json"

copy_if_exists "${PROJECT_ROOT}/data/normalized_evidence_graph_report.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/graph/normalized_evidence_report.md"

copy_if_exists "${PROJECT_ROOT}/data/section_plan_graph.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/graph/section_plan.json"

copy_if_exists "${PROJECT_ROOT}/data/section_plan_graph.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/graph/section_plan.md"

copy_if_exists "${PROJECT_ROOT}/data/draft_section_graph.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/graph/draft_section.md"

copy_if_exists "${PROJECT_ROOT}/data/draft_prompt_graph.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/graph/draft_prompt.md"

copy_if_exists "${PROJECT_ROOT}/data/draft_manifest_graph.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/graph/draft_manifest.json"

copy_if_exists "${PROJECT_ROOT}/data/verification_graph.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/graph/verification.md"

copy_if_exists "${PROJECT_ROOT}/data/verification_graph.csv" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/graph/verification.csv"

copy_if_exists "${PROJECT_ROOT}/data/verification_manifest_graph.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/graph/verification_manifest.json"

copy_if_exists "${PROJECT_ROOT}/data/semantic_verification_graph.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/graph/semantic_verification.md"

copy_if_exists "${PROJECT_ROOT}/data/semantic_verification_graph.csv" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/graph/semantic_verification.csv"

copy_if_exists "${PROJECT_ROOT}/data/semantic_verification_graph.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/graph/semantic_verification.json"

# Hybrid outputs
copy_if_exists "${PROJECT_ROOT}/data/current_evidence_hybrid.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/hybrid/current_evidence.json"

copy_if_exists "${PROJECT_ROOT}/data/normalized_evidence_hybrid.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/hybrid/normalized_evidence.json"

copy_if_exists "${PROJECT_ROOT}/data/normalized_evidence_hybrid_report.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/hybrid/normalized_evidence_report.md"

copy_if_exists "${PROJECT_ROOT}/data/section_plan_hybrid.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/hybrid/section_plan.json"

copy_if_exists "${PROJECT_ROOT}/data/section_plan_hybrid.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/hybrid/section_plan.md"

copy_if_exists "${PROJECT_ROOT}/data/draft_section_hybrid.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/hybrid/draft_section.md"

copy_if_exists "${PROJECT_ROOT}/data/draft_prompt_hybrid.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/hybrid/draft_prompt.md"

copy_if_exists "${PROJECT_ROOT}/data/draft_manifest_hybrid.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/hybrid/draft_manifest.json"

copy_if_exists "${PROJECT_ROOT}/data/verification_hybrid.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/hybrid/verification.md"

copy_if_exists "${PROJECT_ROOT}/data/verification_hybrid.csv" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/hybrid/verification.csv"

copy_if_exists "${PROJECT_ROOT}/data/verification_manifest_hybrid.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/hybrid/verification_manifest.json"

copy_if_exists "${PROJECT_ROOT}/data/semantic_verification_hybrid.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/hybrid/semantic_verification.md"

copy_if_exists "${PROJECT_ROOT}/data/semantic_verification_hybrid.csv" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/hybrid/semantic_verification.csv"

copy_if_exists "${PROJECT_ROOT}/data/semantic_verification_hybrid.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/hybrid/semantic_verification.json"

# Benchmark comparison outputs
copy_if_exists "${PROJECT_ROOT}/data/benchmark_comparison.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/benchmark_comparison.md"

copy_if_exists "${PROJECT_ROOT}/data/benchmark_comparison.csv" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/benchmark_comparison.csv"

copy_if_exists "${PROJECT_ROOT}/data/benchmark_comparison.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/benchmark_comparison.json"

# History outputs, if present
copy_if_exists "${PROJECT_ROOT}/data/historical_analogs.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/history/historical_analogs.json"

copy_if_exists "${PROJECT_ROOT}/data/historical_style_examples.json" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/history/historical_style_examples.json"

copy_if_exists "${PROJECT_ROOT}/data/historical_retrieval_report.md" \
  "${PROJECT_ROOT}/data/${CHAPTER_ID}/history/historical_retrieval_report.md"

# ---------------------------------------------------------------------
# 6. Create lightweight wrapper scripts only if they are empty placeholders
# ---------------------------------------------------------------------

echo
echo "============================================================"
echo "Creating optional wrapper templates for future refactor"
echo "============================================================"

create_wrapper_if_empty() {
  local path="$1"
  local module="$2"

  if [ -f "$path" ] && [ ! -s "$path" ]; then
    cat > "$path" <<EOF
#!/usr/bin/env python3
"""
Thin CLI wrapper.

The reusable implementation should live in:
    ${module}
"""

from ${module} import main


if __name__ == "__main__":
    main()
EOF
    chmod +x "$path"
    echo "Created wrapper: $path"
  else
    echo "Not empty or missing, left unchanged: $path"
  fi
}

# These wrappers will only be created if the files are empty placeholders.
# If you copied your current scripts above, they will not be overwritten.
create_wrapper_if_empty "${PROJECT_ROOT}/scripts/verify_section.py" "eb_benchmark.marker_verification"
create_wrapper_if_empty "${PROJECT_ROOT}/scripts/verify_semantic_support.py" "eb_benchmark.semantic_verification"
create_wrapper_if_empty "${PROJECT_ROOT}/scripts/build_benchmark_comparison.py" "eb_benchmark.benchmark_comparison"
create_wrapper_if_empty "${PROJECT_ROOT}/scripts/retrieve_history.py" "eb_benchmark.history_retrieval"

# ---------------------------------------------------------------------
# 7. Write a migration note
# ---------------------------------------------------------------------

echo
echo "============================================================"
echo "Writing migration note"
echo "============================================================"

MIGRATION_NOTE="${ARCHIVE_ROOT}/MIGRATION_NOTE.md"

cat > "${MIGRATION_NOTE}" <<EOF
# Migration note

Timestamp: ${TIMESTAMP}

This archive contains the working scripts before restructuring the project into:

- eb_benchmark/
- scripts/
- chapters/
- data/{chapter_id}/{mode}/

The migration script copied, not moved, files from the old flat layout.

Important:
- Original files were not deleted.
- Current working scripts were archived in:
  ${ARCHIVE_ROOT}
- Current generated outputs were archived in:
  ${ARCHIVE_OUTPUTS_ROOT}

The current cyclical_movement outputs were staged into:

- data/cyclical_movement/vector/
- data/cyclical_movement/graph/
- data/cyclical_movement/hybrid/
- data/cyclical_movement/history/

Next recommended step:
Refactor one deterministic script first, preferably verify_section.py, into:

- eb_benchmark/marker_verification.py
- scripts/verify_section.py as a thin wrapper
EOF

echo "Wrote migration note: ${MIGRATION_NOTE}"

# ---------------------------------------------------------------------
# 8. Final summary
# ---------------------------------------------------------------------

echo
echo "============================================================"
echo "Done"
echo "============================================================"
echo
echo "Archived scripts:"
echo "  ${ARCHIVE_ROOT}"
echo
echo "Archived outputs:"
echo "  ${ARCHIVE_OUTPUTS_ROOT}"
echo
echo "Staged scripts:"
echo "  ${PROJECT_ROOT}/scripts/"
echo
echo "Staged cyclical_movement outputs:"
echo "  ${PROJECT_ROOT}/data/cyclical_movement/"
echo
echo "Recommended next command:"
echo "  find ${PROJECT_ROOT}/scripts -maxdepth 1 -type f -print"
echo
