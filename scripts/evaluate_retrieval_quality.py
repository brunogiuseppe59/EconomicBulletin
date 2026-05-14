#!/usr/bin/env python3
"""
evaluate_retrieval_quality.py

Evaluate retrieval-quality and generation-grounding metrics for one generated
Economic Bulletin chapter.

This script is designed for long-form RAG chapter generation, not short QA.

It computes:

1. Faithfulness
   - Read from semantic_verification.json if available.
   - This should come from verify_semantic_support.py.
   - If semantic verification is not provided, faithfulness is reported as null.

2. Context precision proxy
   - For each cited paragraph, rank all evidence items by BM25 similarity.
   - A citation is considered lexically aligned if the cited evidence appears
     in the top-k BM25 matches for that paragraph.
   - This is not semantic proof, but it is a useful diagnostic.

3. Context recall
   - Fraction of planned evidence IDs that are used in the draft.

4. Answer relevance proxy
   - Block coverage: does the draft use evidence from the planned blocks?
   - Keyword coverage: does the draft contain chapter-relevant terms?

5. BM25 lexical overlap
   - Alignment@1, Alignment@3, Alignment@5.
   - Mean best cited evidence rank.
   - Mean best cited BM25 score.

Typical usage:

python scripts/evaluate_retrieval_quality.py \
  --chapter-id cyclical_movement \
  --retrieval-mode hybrid \
  --draft data/cyclical_movement/runs/<RUN_ID>/hybrid/draft_section.md \
  --evidence data/cyclical_movement/runs/<RUN_ID>/hybrid/normalized_evidence.json \
  --plan data/cyclical_movement/runs/<RUN_ID>/hybrid/section_plan.json \
  --verification-manifest data/cyclical_movement/runs/<RUN_ID>/hybrid/verification_manifest.json \
  --semantic-json data/cyclical_movement/runs/<RUN_ID>/hybrid/semantic_verification.json \
  --output-json data/cyclical_movement/runs/<RUN_ID>/hybrid/retrieval_quality_metrics.json \
  --output-csv data/cyclical_movement/runs/<RUN_ID>/hybrid/retrieval_quality_metrics.csv \
  --output-md data/cyclical_movement/runs/<RUN_ID>/hybrid/retrieval_quality_metrics.md \
  --keyword GDP \
  --keyword growth \
  --keyword consumption \
  --keyword investment \
  --keyword industrial-production \
  --keyword exports \
  --keyword confidence
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple


# ---------------------------------------------------------------------
# Regex
# ---------------------------------------------------------------------

MARKER_BLOCK_RE = re.compile(r"\[([^\[\]]*?E\d{3,6}[^\[\]]*?)\]")
EVIDENCE_ID_RE = re.compile(r"\bE\d{3,6}\b")
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+")


# ---------------------------------------------------------------------
# I/O
# ---------------------------------------------------------------------

def read_text(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return path.read_text(encoding="utf-8")


def read_json(path: Path) -> Any:
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------
# Markdown / marker parsing
# ---------------------------------------------------------------------

def split_paragraphs(markdown_text: str) -> List[str]:
    blocks = re.split(r"\n\s*\n", markdown_text.strip())
    return [block.strip() for block in blocks if block.strip()]


def is_heading(text: str) -> bool:
    return bool(HEADING_RE.match(text))


def strip_evidence_markers(text: str) -> str:
    return MARKER_BLOCK_RE.sub("", text).strip()


def extract_evidence_ids(text: str) -> List[str]:
    ids: List[str] = []
    for block_match in MARKER_BLOCK_RE.finditer(text):
        ids.extend(EVIDENCE_ID_RE.findall(block_match.group(1)))
    return ids


def count_words(text: str) -> int:
    return len(re.findall(r"\b[\w€$£%.,-]+\b", text, flags=re.UNICODE))


def text_preview(text: str, max_chars: int = 220) -> str:
    compact = re.sub(r"\s+", " ", text).strip()
    if len(compact) <= max_chars:
        return compact
    return compact[: max_chars - 1] + "…"


# ---------------------------------------------------------------------
# Evidence helpers
# ---------------------------------------------------------------------

def get_evidence_items(evidence_json: Any) -> List[Dict[str, Any]]:
    """
    Expect canonical normalized_evidence.v1:

        {
          "items": [...]
        }

    A list is also accepted for emergency compatibility.
    """

    if isinstance(evidence_json, list):
        return [x for x in evidence_json if isinstance(x, dict)]

    if isinstance(evidence_json, dict) and isinstance(evidence_json.get("items"), list):
        return [x for x in evidence_json["items"] if isinstance(x, dict)]

    raise ValueError(
        "Could not find evidence items. Expected canonical normalized evidence "
        "with top-level key 'items'."
    )


def infer_evidence_id(item: Dict[str, Any], fallback_index: int) -> str:
    for key in ("evidence_id", "id", "source_id"):
        value = item.get(key)
        if isinstance(value, str) and EVIDENCE_ID_RE.fullmatch(value.strip()):
            return value.strip()
    return f"E{fallback_index:04d}"


def evidence_text(item: Dict[str, Any]) -> str:
    """
    Build a text field for BM25 matching.

    Includes main text, raw excerpt, graph evidence, and supporting chunks.
    """

    parts: List[str] = []

    for key in ("source_name", "source_type", "text", "raw_excerpt", "claim"):
        value = item.get(key)
        if isinstance(value, str) and value.strip():
            parts.append(value.strip())

    graph_ref = item.get("graph_ref")
    if isinstance(graph_ref, dict):
        for key in ("source", "relation", "target"):
            value = graph_ref.get(key)
            if isinstance(value, str) and value.strip():
                parts.append(value.strip())

        rel_props = graph_ref.get("relationship_properties")
        if isinstance(rel_props, dict):
            evidence = rel_props.get("evidence")
            if isinstance(evidence, str) and evidence.strip():
                parts.append(evidence.strip())

    chunks = item.get("supporting_chunks")
    if isinstance(chunks, list):
        for chunk in chunks:
            if isinstance(chunk, dict):
                for key in ("text", "chunk_text", "raw_excerpt"):
                    value = chunk.get(key)
                    if isinstance(value, str) and value.strip():
                        parts.append(value.strip())
            elif isinstance(chunk, str) and chunk.strip():
                parts.append(chunk.strip())

    return "\n".join(parts)


def build_evidence_index(items: Sequence[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    index: Dict[str, Dict[str, Any]] = {}

    for i, item in enumerate(items, start=1):
        eid = infer_evidence_id(item, i)
        item_copy = dict(item)
        item_copy["evidence_id"] = eid
        item_copy["_bm25_text"] = evidence_text(item_copy)
        index[eid] = item_copy

    return index


# ---------------------------------------------------------------------
# Plan helpers
# ---------------------------------------------------------------------

def collect_evidence_ids_recursively(obj: Any) -> Set[str]:
    found: Set[str] = set()

    if isinstance(obj, str):
        found.update(EVIDENCE_ID_RE.findall(obj))
    elif isinstance(obj, list):
        for x in obj:
            found.update(collect_evidence_ids_recursively(x))
    elif isinstance(obj, dict):
        for x in obj.values():
            found.update(collect_evidence_ids_recursively(x))

    return found


def extract_plan_block_mapping(plan_json: Any) -> Dict[str, str]:
    """
    Return evidence_id -> block_id mapping, if discoverable.

    Supports common plan shapes such as:
      selected_evidence: [{evidence_id, block_id/block/category}, ...]
      blocks: [{block_id, evidence/evidence_ids/items}, ...]
    """

    mapping: Dict[str, str] = {}

    def visit(obj: Any, current_block: Optional[str] = None) -> None:
        if isinstance(obj, dict):
            block = (
                obj.get("block_id")
                or obj.get("block")
                or obj.get("block_name")
                or obj.get("category")
                or current_block
            )

            eid = obj.get("evidence_id") or obj.get("id")
            if isinstance(eid, str) and EVIDENCE_ID_RE.fullmatch(eid) and block:
                mapping[eid] = str(block)

            # Some plans store evidence IDs as a list.
            for key in ("evidence_ids", "selected_evidence_ids", "primary_support_ids"):
                value = obj.get(key)
                if isinstance(value, list) and block:
                    for x in value:
                        if isinstance(x, str) and EVIDENCE_ID_RE.fullmatch(x):
                            mapping[x] = str(block)

            for value in obj.values():
                visit(value, current_block=str(block) if block else current_block)

        elif isinstance(obj, list):
            for x in obj:
                visit(x, current_block=current_block)

    visit(plan_json)

    return mapping


# ---------------------------------------------------------------------
# BM25
# ---------------------------------------------------------------------

STOPWORDS = {
    # English
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were",
    "has", "have", "had", "not", "but", "its", "into", "over", "under", "more",
    "less", "than", "then", "also", "only", "such", "their", "there", "been",
    # Italian
    "nel", "nella", "della", "delle", "degli", "del", "dei", "con", "per",
    "che", "una", "uno", "gli", "alla", "alle", "sul", "sulla", "sono",
    "stato", "stata", "questo", "questa", "anche", "come", "dopo", "prima",
}


def tokenize(text: str) -> List[str]:
    tokens = re.findall(r"\b[A-Za-zÀ-ÿ0-9][A-Za-zÀ-ÿ0-9\-]{1,}\b", text.lower())
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]


class BM25Index:
    """
    Small self-contained BM25 implementation.

    Good enough for benchmark diagnostics and avoids external dependencies.
    """

    def __init__(self, documents: Dict[str, str], k1: float = 1.5, b: float = 0.75):
        self.documents = documents
        self.k1 = k1
        self.b = b

        self.doc_tokens: Dict[str, List[str]] = {
            doc_id: tokenize(text)
            for doc_id, text in documents.items()
        }

        self.doc_lengths: Dict[str, int] = {
            doc_id: len(tokens)
            for doc_id, tokens in self.doc_tokens.items()
        }

        self.avgdl = (
            sum(self.doc_lengths.values()) / len(self.doc_lengths)
            if self.doc_lengths
            else 0.0
        )

        self.doc_freq: Counter[str] = Counter()

        for tokens in self.doc_tokens.values():
            for token in set(tokens):
                self.doc_freq[token] += 1

        self.n_docs = len(self.doc_tokens)

    def idf(self, term: str) -> float:
        df = self.doc_freq.get(term, 0)
        return math.log(1.0 + (self.n_docs - df + 0.5) / (df + 0.5))

    def score(self, query: str, doc_id: str) -> float:
        query_terms = tokenize(query)
        if not query_terms:
            return 0.0

        tokens = self.doc_tokens.get(doc_id, [])
        if not tokens:
            return 0.0

        tf = Counter(tokens)
        dl = self.doc_lengths.get(doc_id, 0)

        score = 0.0

        for term in query_terms:
            freq = tf.get(term, 0)
            if freq == 0:
                continue

            numerator = freq * (self.k1 + 1.0)
            denominator = freq + self.k1 * (1.0 - self.b + self.b * dl / (self.avgdl or 1.0))
            score += self.idf(term) * numerator / denominator

        return score

    def rank(self, query: str) -> List[Tuple[str, float]]:
        scores = [
            (doc_id, self.score(query, doc_id))
            for doc_id in self.documents.keys()
        ]
        scores.sort(key=lambda pair: pair[1], reverse=True)
        return scores


# ---------------------------------------------------------------------
# Metric computation
# ---------------------------------------------------------------------

def parse_draft_rows(draft_text: str) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []

    for i, paragraph in enumerate(split_paragraphs(draft_text), start=1):
        clean = strip_evidence_markers(paragraph)
        rows.append(
            {
                "paragraph_index": i,
                "is_heading": is_heading(paragraph),
                "word_count": count_words(paragraph),
                "text": paragraph,
                "clean_text": clean,
                "preview": text_preview(clean),
                "evidence_ids": extract_evidence_ids(paragraph),
            }
        )

    return rows


def compute_bm25_metrics(
    draft_rows: Sequence[Dict[str, Any]],
    evidence_index: Dict[str, Dict[str, Any]],
    top_k_values: Sequence[int] = (1, 3, 5),
) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:

    documents = {
        eid: item.get("_bm25_text", "")
        for eid, item in evidence_index.items()
    }

    bm25 = BM25Index(documents)

    cited_rows = [
        row for row in draft_rows
        if not row["is_heading"] and row["evidence_ids"]
    ]

    paragraph_details: List[Dict[str, Any]] = []

    alignment_hits = {k: 0 for k in top_k_values}
    total_cited_paragraphs = len(cited_rows)

    total_cited_links = 0
    cited_links_in_top5 = 0

    best_ranks: List[int] = []
    best_scores: List[float] = []

    for row in cited_rows:
        rankings = bm25.rank(row["clean_text"])
        rank_by_id = {eid: rank for rank, (eid, _) in enumerate(rankings, start=1)}
        score_by_id = {eid: score for eid, score in rankings}

        cited_ids = [eid for eid in row["evidence_ids"] if eid in evidence_index]
        cited_ranks = [rank_by_id[eid] for eid in cited_ids if eid in rank_by_id]
        cited_scores = [score_by_id[eid] for eid in cited_ids if eid in score_by_id]

        total_cited_links += len(cited_ids)
        cited_links_in_top5 += sum(1 for rank in cited_ranks if rank <= 5)

        best_rank = min(cited_ranks) if cited_ranks else None
        best_score = max(cited_scores) if cited_scores else 0.0

        if best_rank is not None:
            best_ranks.append(best_rank)
            best_scores.append(best_score)

        for k in top_k_values:
            if best_rank is not None and best_rank <= k:
                alignment_hits[k] += 1

        top_matches = [
            {
                "evidence_id": eid,
                "score": round(score, 4),
            }
            for eid, score in rankings[:5]
        ]

        paragraph_details.append(
            {
                "paragraph_index": row["paragraph_index"],
                "evidence_ids": cited_ids,
                "best_cited_rank": best_rank,
                "best_cited_score": round(best_score, 4),
                "top_bm25_matches": top_matches,
                "preview": row["preview"],
            }
        )

    metrics: Dict[str, Any] = {
        "cited_paragraph_count": total_cited_paragraphs,
        "total_cited_links": total_cited_links,
        "bm25_cited_link_precision_at_5": (
            round(cited_links_in_top5 / total_cited_links, 4)
            if total_cited_links
            else 0.0
        ),
        "mean_best_cited_bm25_rank": (
            round(sum(best_ranks) / len(best_ranks), 2)
            if best_ranks
            else None
        ),
        "mean_best_cited_bm25_score": (
            round(sum(best_scores) / len(best_scores), 4)
            if best_scores
            else 0.0
        ),
    }

    for k in top_k_values:
        metrics[f"bm25_alignment_at_{k}"] = (
            round(alignment_hits[k] / total_cited_paragraphs, 4)
            if total_cited_paragraphs
            else 0.0
        )

    return metrics, paragraph_details


def compute_context_recall(
    draft_rows: Sequence[Dict[str, Any]],
    planned_ids: Set[str],
    available_ids: Set[str],
) -> Dict[str, Any]:

    used_ids = {
        eid
        for row in draft_rows
        for eid in row["evidence_ids"]
        if eid in available_ids
    }

    return {
        "planned_evidence_count": len(planned_ids),
        "used_evidence_count": len(used_ids),
        "planned_context_recall": (
            round(len(used_ids & planned_ids) / len(planned_ids), 4)
            if planned_ids
            else 0.0
        ),
        "available_context_recall": (
            round(len(used_ids & available_ids) / len(available_ids), 4)
            if available_ids
            else 0.0
        ),
        "unused_planned_evidence_ids": sorted(planned_ids - used_ids),
    }


def compute_answer_relevance(
    draft_text: str,
    draft_rows: Sequence[Dict[str, Any]],
    plan_block_mapping: Dict[str, str],
    keywords: Sequence[str],
) -> Dict[str, Any]:

    used_ids = {
        eid
        for row in draft_rows
        for eid in row["evidence_ids"]
    }

    planned_blocks = set(plan_block_mapping.values())
    used_blocks = {
        plan_block_mapping[eid]
        for eid in used_ids
        if eid in plan_block_mapping
    }

    block_coverage = (
        len(used_blocks) / len(planned_blocks)
        if planned_blocks
        else 0.0
    )

    normalized_draft = draft_text.lower().replace("_", " ").replace("-", " ")

    keyword_hits = []
    for keyword in keywords:
        normalized_keyword = keyword.lower().replace("_", " ").replace("-", " ")
        if normalized_keyword in normalized_draft:
            keyword_hits.append(keyword)

    keyword_coverage = (
        len(keyword_hits) / len(keywords)
        if keywords
        else 0.0
    )

    # This is a deterministic answer relevance proxy.
    # Block coverage gets more weight than keyword matching.
    answer_relevance_score = 100.0 * (0.70 * block_coverage + 0.30 * keyword_coverage)

    return {
        "planned_block_count": len(planned_blocks),
        "used_block_count": len(used_blocks),
        "planned_blocks": sorted(planned_blocks),
        "used_blocks": sorted(used_blocks),
        "missing_blocks": sorted(planned_blocks - used_blocks),
        "block_coverage_score": round(100.0 * block_coverage, 2),
        "keyword_count": len(keywords),
        "keyword_hits": keyword_hits,
        "keyword_coverage_score": round(100.0 * keyword_coverage, 2),
        "answer_relevance_score": round(answer_relevance_score, 2),
    }


def extract_faithfulness_from_semantic(semantic_json: Optional[Any]) -> Dict[str, Any]:
    """
    Extract faithfulness metrics from verify_semantic_support.py output.

    If no semantic JSON is provided, return null-like values.
    """

    if not isinstance(semantic_json, dict):
        return {
            "faithfulness_available": False,
            "strict_rag_faithfulness_score": None,
            "strict_supported_paragraphs": None,
            "strict_partially_supported_paragraphs": None,
            "strict_unsupported_paragraphs": None,
            "strict_not_checkable_paragraphs": None,
            "unsupported_claim_count": None,
            "not_checkable_claim_count": None,
        }

    summary = semantic_json.get("summary")
    if not isinstance(summary, dict):
        return {
            "faithfulness_available": False,
            "strict_rag_faithfulness_score": None,
            "strict_supported_paragraphs": None,
            "strict_partially_supported_paragraphs": None,
            "strict_unsupported_paragraphs": None,
            "strict_not_checkable_paragraphs": None,
            "unsupported_claim_count": None,
            "not_checkable_claim_count": None,
        }

    return {
        "faithfulness_available": True,
        "strict_rag_faithfulness_score": summary.get("semantic_support_score"),
        "strict_supported_paragraphs": summary.get("strict_supported_paragraphs"),
        "strict_partially_supported_paragraphs": summary.get("strict_partially_supported_paragraphs"),
        "strict_unsupported_paragraphs": summary.get("strict_unsupported_paragraphs"),
        "strict_not_checkable_paragraphs": summary.get("strict_not_checkable_paragraphs"),
        "unsupported_claim_count": summary.get("unsupported_claim_count"),
        "not_checkable_claim_count": summary.get("not_checkable_claim_count"),
    }


def build_overall_retrieval_quality_score(metrics: Dict[str, Any]) -> float:
    """
    Combined retrieval quality score.

    If faithfulness is unavailable, redistribute its weight to BM25/context/relevance.
    """

    faithfulness = metrics.get("strict_rag_faithfulness_score")

    context_precision = 100.0 * float(metrics.get("bm25_cited_link_precision_at_5", 0.0))
    context_recall = 100.0 * float(metrics.get("planned_context_recall", 0.0))
    answer_relevance = float(metrics.get("answer_relevance_score", 0.0))
    bm25_alignment = 100.0 * float(metrics.get("bm25_alignment_at_3", 0.0))

    if faithfulness is None:
        score = (
            0.30 * context_precision
            + 0.30 * context_recall
            + 0.25 * answer_relevance
            + 0.15 * bm25_alignment
        )
    else:
        score = (
            0.35 * float(faithfulness)
            + 0.20 * context_precision
            + 0.20 * context_recall
            + 0.15 * answer_relevance
            + 0.10 * bm25_alignment
        )

    return round(score, 2)


# ---------------------------------------------------------------------
# Writers
# ---------------------------------------------------------------------

def write_csv(path: Path, paragraph_details: Sequence[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "paragraph_index",
        "evidence_ids",
        "best_cited_rank",
        "best_cited_score",
        "top_bm25_matches",
        "preview",
    ]

    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for row in paragraph_details:
            writer.writerow(
                {
                    "paragraph_index": row["paragraph_index"],
                    "evidence_ids": "; ".join(row["evidence_ids"]),
                    "best_cited_rank": row["best_cited_rank"],
                    "best_cited_score": row["best_cited_score"],
                    "top_bm25_matches": json.dumps(row["top_bm25_matches"], ensure_ascii=False),
                    "preview": row["preview"],
                }
            )


def write_markdown(path: Path, metrics: Dict[str, Any], paragraph_details: Sequence[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    lines: List[str] = []

    lines.append(f"# Retrieval quality metrics — {metrics['retrieval_mode']}")
    lines.append("")
    lines.append(f"Chapter: `{metrics['chapter_id']}`")
    lines.append("")

    lines.append("## Summary")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|---|---:|")

    summary_keys = [
        "faithfulness_available",
        "strict_rag_faithfulness_score",
        "planned_context_recall",
        "available_context_recall",
        "bm25_cited_link_precision_at_5",
        "bm25_alignment_at_1",
        "bm25_alignment_at_3",
        "bm25_alignment_at_5",
        "mean_best_cited_bm25_rank",
        "block_coverage_score",
        "keyword_coverage_score",
        "answer_relevance_score",
        "overall_retrieval_quality_score",
    ]

    for key in summary_keys:
        lines.append(f"| `{key}` | {metrics.get(key)} |")

    lines.append("")

    lines.append("## Block coverage")
    lines.append("")
    lines.append(f"- Planned blocks: `{', '.join(metrics.get('planned_blocks', []))}`")
    lines.append(f"- Used blocks: `{', '.join(metrics.get('used_blocks', []))}`")
    lines.append(f"- Missing blocks: `{', '.join(metrics.get('missing_blocks', []))}`")
    lines.append("")

    lines.append("## Keyword hits")
    lines.append("")
    hits = metrics.get("keyword_hits", [])
    if hits:
        for hit in hits:
            lines.append(f"- `{hit}`")
    else:
        lines.append("_No configured keywords were found._")
    lines.append("")

    lines.append("## BM25 paragraph diagnostics")
    lines.append("")
    lines.append("| Paragraph | Best cited rank | Best cited score | Evidence IDs | Preview |")
    lines.append("|---:|---:|---:|---|---|")

    for row in paragraph_details:
        ids = ", ".join(f"`{eid}`" for eid in row["evidence_ids"])
        preview = str(row["preview"]).replace("|", "\\|")
        lines.append(
            f"| {row['paragraph_index']} "
            f"| {row['best_cited_rank']} "
            f"| {row['best_cited_score']} "
            f"| {ids} "
            f"| {preview} |"
        )

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compute retrieval quality metrics for one RAG-generated chapter."
    )

    parser.add_argument("--chapter-id", required=True)
    parser.add_argument("--retrieval-mode", required=True, choices=["vector", "graph", "hybrid"])

    parser.add_argument("--draft", required=True, type=Path)
    parser.add_argument("--evidence", required=True, type=Path)
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--verification-manifest", required=False, type=Path)
    parser.add_argument("--semantic-json", required=False, type=Path)

    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-csv", required=True, type=Path)
    parser.add_argument("--output-md", required=True, type=Path)

    parser.add_argument(
        "--keyword",
        action="append",
        default=[],
        help="Chapter relevance keyword. Can be repeated.",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    draft_text = read_text(args.draft)
    evidence_json = read_json(args.evidence)
    plan_json = read_json(args.plan)

    semantic_json = None
    if args.semantic_json and args.semantic_json.exists():
        semantic_json = read_json(args.semantic_json)

    evidence_items = get_evidence_items(evidence_json)
    evidence_index = build_evidence_index(evidence_items)

    draft_rows = parse_draft_rows(draft_text)
    available_ids = set(evidence_index.keys())
    planned_ids = collect_evidence_ids_recursively(plan_json)
    plan_block_mapping = extract_plan_block_mapping(plan_json)

    bm25_metrics, paragraph_details = compute_bm25_metrics(
        draft_rows=draft_rows,
        evidence_index=evidence_index,
    )

    context_metrics = compute_context_recall(
        draft_rows=draft_rows,
        planned_ids=planned_ids,
        available_ids=available_ids,
    )

    relevance_metrics = compute_answer_relevance(
        draft_text=draft_text,
        draft_rows=draft_rows,
        plan_block_mapping=plan_block_mapping,
        keywords=args.keyword,
    )

    faithfulness_metrics = extract_faithfulness_from_semantic(semantic_json)

    metrics: Dict[str, Any] = {
        "chapter_id": args.chapter_id,
        "retrieval_mode": args.retrieval_mode,
        "draft_path": str(args.draft),
        "evidence_path": str(args.evidence),
        "plan_path": str(args.plan),
        "semantic_json_path": str(args.semantic_json) if args.semantic_json else None,
        "draft_word_count": count_words(draft_text),
        "evidence_item_count": len(evidence_items),
        **faithfulness_metrics,
        **context_metrics,
        **relevance_metrics,
        **bm25_metrics,
    }

    metrics["overall_retrieval_quality_score"] = build_overall_retrieval_quality_score(metrics)

    output = {
        "summary": metrics,
        "paragraph_bm25_details": paragraph_details,
    }

    write_json(args.output_json, output)
    write_csv(args.output_csv, paragraph_details)
    write_markdown(args.output_md, metrics, paragraph_details)

    print(json.dumps(metrics, indent=2, ensure_ascii=False))
    print(f"Wrote JSON: {args.output_json}")
    print(f"Wrote CSV: {args.output_csv}")
    print(f"Wrote Markdown: {args.output_md}")


if __name__ == "__main__":
    main()
