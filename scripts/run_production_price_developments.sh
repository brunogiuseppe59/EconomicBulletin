#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
cd "${PROJECT_ROOT}"

# ---------------------------------------------------------------------
# Full production run for one chapter and three RAG architectures.
#
# Chapter:
#   price_developments
#
# Modes:
#   vector
#   graph
#   hybrid
#
# Stages:
#   collect -> normalize -> plan -> draft -> verify -> compare
#
# Optional:
#   semantic verification can be enabled by setting RUN_SEMANTIC=1.
#
# This script writes to a timestamped run directory so the current baseline
# is not overwritten.
# ---------------------------------------------------------------------

CHAPTER_ID="price_developments"
# ---------------------------------------------------------------------
# Models
#
# Use a different model per RAG mode if desired.
# This avoids automatically using the large Gemma model for vector mode.
#
# You can override these at runtime, e.g.
#   VECTOR_MODEL="llama3.1:8b" GRAPH_MODEL="gemma4:31b" 
# HYBRID_MODEL="gemma4:31b" ./run_production_cyclical_movement.sh
# ---------------------------------------------------------------------

VECTOR_MODEL="${VECTOR_MODEL:-llama3.1:latest}"
GRAPH_MODEL="${GRAPH_MODEL:-gemma4:31b-it-q8_0}"
HYBRID_MODEL="${HYBRID_MODEL:-gemma4:31b-it-q8_0}"
MODEL="${MODEL:-gemma4:31b-it-q8_0}"

QUARTER="${QUARTER:-2026Q2}"
TARGET_GEOGRAPHY="${TARGET_GEOGRAPHY:-Italy}"

# TIMESTAMP="$(date +"%Y%m%d")"
TIMESTAMP="2026_5_11"
RUN_DIR="data/${CHAPTER_ID}/runs/${TIMESTAMP}"
#RUN_DIR="/$HOME/graphrag_project/EconomicBulletin/data/${CHAPTER_ID}/runs/${TIMESTAMP}"

SOURCE_MANIFEST="chapters/${CHAPTER_ID}/config/source_manifest.json"
CHAPTERS_CONFIG="configs/chapters.yaml"


NEO4J_URI="${NEO4J_URI:-bolt://localhost:7687}"
NEO4J_USER="${NEO4J_USER:-neo4j}"
NEO4J_PASSWORD="${NEO4J_PASSWORD:-pwd1279!}"
NEO4J_DATABASE="${NEO4J_DATABASE:-neo4j}"

RUN_SEMANTIC="${RUN_SEMANTIC:-0}"

MAX_EVIDENCE_ITEMS="${MAX_EVIDENCE_ITEMS:-24}"
MAX_ITEMS_PER_BLOCK="${MAX_ITEMS_PER_BLOCK:-6}"
TARGET_WORDS_MIN="${TARGET_WORDS_MIN:-1800}"
TARGET_WORDS_MAX="${TARGET_WORDS_MAX:-2400}"
echo "============================================================"
echo "Production run"
echo "============================================================"
echo "Chapter: ${CHAPTER_ID}"
echo "Model:   ${MODEL}"
echo "Run dir: ${RUN_DIR}"
echo "Neo4J_URI URI: ${NEO4J_URI}"
echo

mkdir -p "${RUN_DIR}"

# ---------------------------------------------------------------------
# Safety checks
# ---------------------------------------------------------------------

echo "Checking required files..."

if [ ! -f "${SOURCE_MANIFEST}" ]; then
  echo "ERROR: Missing source manifest: ${SOURCE_MANIFEST}"
  exit 1
fi

if [ ! -s "${SOURCE_MANIFEST}" ]; then
  echo "ERROR: Source manifest exists but is empty: ${SOURCE_MANIFEST}"
  exit 1
fi

if [ ! -f "${CHAPTERS_CONFIG}" ]; then
  echo "WARNING: Missing chapters config: ${CHAPTERS_CONFIG}"
  echo "If your scripts do not require it yet, this is harmless."
fi

echo "OK."
echo

# ---------------------------------------------------------------------
# Run all modes
# ---------------------------------------------------------------------

for MODE in vector graph hybrid; do
  echo "============================================================"
  echo "Running mode: ${MODE}"
  echo "============================================================"


  # MODE driven MODEL selection
  case "${MODE}" in
    vector)
    DRAFT_MODEL="${VECTOR_MODEL}"
    ;;
    graph)
      DRAFT_MODEL="${GRAPH_MODEL}"
      ;;
    hybrid)
      DRAFT_MODEL="${HYBRID_MODEL}"
      ;;
    *)
      echo "ERROR: unknown mode ${MODE}"
    exit 1
    ;;
  esac

  echo "Draft model for ${MODE}: ${DRAFT_MODEL}"

  MODE_DIR="${RUN_DIR}/${MODE}"
  mkdir -p "${MODE_DIR}"
  # ------------------------------------------------------------
  # 1. Collect evidence
  # ------------------------------------------------------------

  echo "[${MODE}] collect evidence"

  python scripts/collect_evidence.py               \
    --chapter-id "${CHAPTER_ID}"                   \
    --retrieval-mode "${MODE}"                     \
    --quarter "${QUARTER}"                         \
    --target-geography "${TARGET_GEOGRAPHY}"       \
    --manifest "${SOURCE_MANIFEST}"                \
    --output "${MODE_DIR}/current_evidence.json"   \
    --neo4j-uri "${NEO4J_URI}"                     \
    --neo4j-user "${NEO4J_USER}"                   \
    --neo4j-password "${NEO4J_PASSWORD}"           \
    --neo4j-database "${NEO4J_DATABASE}"


  # ------------------------------------------------------------
  # 2. Normalize evidence
  # ------------------------------------------------------------

  echo "[${MODE}] normalize evidence"

  python scripts/normalize_evidence.py \
    --input "${MODE_DIR}/current_evidence.json" \
    --output "${MODE_DIR}/normalized_evidence.json" \
    --report "${MODE_DIR}/normalized_evidence_report.md"

  # ------------------------------------------------------------
  # 3. Plan section
  # ------------------------------------------------------------

  echo "[${MODE}] plan section"

  python scripts/plan_section.py \
    --chapter-id "${CHAPTER_ID}" \
    --evidence "${MODE_DIR}/normalized_evidence.json" \
    --output "${MODE_DIR}/section_plan.json" \
    --report "${MODE_DIR}/section_plan.md"       \
    --max-evidence-items "${MAX_EVIDENCE_ITEMS}" \
    --max-items-per-block "${MAX_ITEMS_PER_BLOCK}"

  #if [ -f "${CHAPTERS_CONFIG}" ]; then
  #  python scripts/plan_section.py \
  #    --chapter-id "${CHAPTER_ID}" \
  #    --chapters-config "${CHAPTERS_CONFIG}" \
  #    --retrieval-mode "${MODE}" \
  #    --evidence "${MODE_DIR}/normalized_evidence.json" \
  #    --output "${MODE_DIR}/section_plan.json" \
  #    --report "${MODE_DIR}/section_plan.md"
 # else
 #   python scripts/plan_section.py \
 #     --chapter-id "${CHAPTER_ID}" \
 #     --retrieval-mode "${MODE}" \
 #     --evidence "${MODE_DIR}/normalized_evidence.json" \
 #     --output "${MODE_DIR}/section_plan.json" \
 #     --report "${MODE_DIR}/section_plan.md"
 # fi

  # ------------------------------------------------------------
  # 4. Draft section
  # ------------------------------------------------------------

  echo "[${MODE}] draft section"

  python scripts/draft_section.py \
    --evidence "${MODE_DIR}/normalized_evidence.json" \
    --plan "${MODE_DIR}/section_plan.json" \
    --output "${MODE_DIR}/draft_section.md" \
    --prompt-out "${MODE_DIR}/draft_prompt.md" \
    --manifest-out "${MODE_DIR}/draft_manifest.json" \
    --model "${DRAFT_MODEL}" \
    --temperature 0 \
    --top-p 1 \
    --repeat-penalty 1.05 \
    --target-words-min "${TARGET_WORDS_MIN:-1800}"   \
    --target-words-max "${TARGET_WORDS_MAX:-2400}"   \
    > "${MODE_DIR}/draft_stdout.log" \
    2> "${MODE_DIR}/draft_stderr.log"

if [ ! -s "${MODE_DIR}/draft_section.md" ]; then
  echo "ERROR: draft was not created or is empty:"
  echo "  ${MODE_DIR}/draft_section.md"
  echo
  echo "Files currently present in ${MODE_DIR}:"
  find "${MODE_DIR}" -maxdepth 1 -type f -print | sort
  exit 1
fi

  # ------------------------------------------------------------
  # 5. Marker-level verification
  # ------------------------------------------------------------

  echo "[${MODE}] marker verification"

  python scripts/verify_section.py \
    --chapter-id "${CHAPTER_ID}" \
    --retrieval-mode "${MODE}" \
    --draft "${MODE_DIR}/draft_section.md" \
    --evidence "${MODE_DIR}/normalized_evidence.json" \
    --plan "${MODE_DIR}/section_plan.json" \
    --report "${MODE_DIR}/verification.md" \
    --csv "${MODE_DIR}/verification.csv" \
    --manifest "${MODE_DIR}/verification_manifest.json"

  # ------------------------------------------------------------
  # 6. Optional semantic verification
  # ------------------------------------------------------------

  if [ "${RUN_SEMANTIC}" = "1" ]; then
    echo "[${MODE}] semantic verification"

    python scripts/verify_semantic_support.py \
      --chapter-id "${CHAPTER_ID}" \
      --retrieval-mode "${MODE}" \
      --draft "${MODE_DIR}/draft_section.md" \
      --evidence "${MODE_DIR}/normalized_evidence.json" \
      --output-md "${MODE_DIR}/semantic_verification.md" \
      --output-csv "${MODE_DIR}/semantic_verification.csv" \
      --output-json "${MODE_DIR}/semantic_verification.json" \
      --model "${MODEL}" \
      --temperature 0 \
      --top-p 1 \
      --repeat-penalty 1.05
  fi

  echo "[${MODE}] done"
  echo
done

# ---------------------------------------------------------------------
# 7. Build benchmark comparison
# ---------------------------------------------------------------------

echo "============================================================"
echo "Building benchmark comparison"
echo "============================================================"

python scripts/build_benchmark_comparison.py \
  --vector "${RUN_DIR}/vector/verification_manifest.json" \
  --graph "${RUN_DIR}/graph/verification_manifest.json" \
  --hybrid "${RUN_DIR}/hybrid/verification_manifest.json" \
  --csv "${RUN_DIR}/benchmark_comparison.csv" \
  --markdown "${RUN_DIR}/benchmark_comparison.md" \
  --json "${RUN_DIR}/benchmark_comparison.json"

echo
echo "============================================================"
echo "Production run completed"
echo "============================================================"
echo "Run directory:"
echo "  ${RUN_DIR}"
echo
echo "Main report:"
echo "  ${RUN_DIR}/benchmark_comparison.md"
