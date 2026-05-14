#!/usr/bin/env python3
"""
Draft an Economic Bulletin chapter/section from a deterministic section plan.

Purpose
-------
This script reads:

- a normalized evidence file produced by normalize_evidence.py
- a section plan produced by plan_section.py

and calls a local LLM through the Ollama API to draft the chapter/section.

It supports the three benchmark modes:

- vector RAG: evidence_backend = manifest_source
- graph RAG: evidence_backend = neo4j
- hybrid RAG: graph evidence + vector evidence

The script preserves traceability by:

- including evidence IDs in the prompt
- asking the model to cite evidence IDs inline in comments/markers
- writing the exact prompt used for the run
- writing a run manifest with model parameters and input paths

Typical usage
-------------

Vector:
python draft_section.py \
  --evidence ./data/normalized_evidence_vector.json \
  --plan ./data/section_plan_vector.json \
  --output ./data/draft_section_vector.md \
  --prompt-out ./data/draft_prompt_vector.md \
  --manifest-out ./data/draft_manifest_vector.json \
  --model gemma4:31b-it-q8_0

Graph:
python draft_section.py \
  --evidence ./data/normalized_evidence_graph.json \
  --plan ./data/section_plan_graph.json \
  --output ./data/draft_section_graph.md \
  --prompt-out ./data/draft_prompt_graph.md \
  --manifest-out ./data/draft_manifest_graph.json \
  --model gemma4:31b-it-q8_0

Hybrid:
python draft_section.py \
  --evidence ./data/normalized_evidence_hybrid.json \
  --plan ./data/section_plan_hybrid.json \
  --output ./data/draft_section_hybrid.md \
  --prompt-out ./data/draft_prompt_hybrid.md \
  --manifest-out ./data/draft_manifest_hybrid.json \
  --model gemma4:31b-it-q8_0
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


DEFAULT_OLLAMA_URL = "http://localhost:11434/api/generate"
DEFAULT_MODEL = "gemma4:31b-it-q8_0"
DEFAULT_TEMPERATURE = 0.0
DEFAULT_TOP_P = 1.0
DEFAULT_REPEAT_PENALTY = 1.05
DEFAULT_TIMEOUT_SECONDS = 1200
DEFAULT_MAX_EVIDENCE_CHARS = 2200


# ---------------------------------------------------------------------
# IO helpers
# ---------------------------------------------------------------------


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_str(value: Any) -> str:
    if value is None:
        return ""
    return str(value)


def collapse_whitespace(text: str) -> str:
    text = safe_str(text).replace("\xa0", " ")
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def truncate_text(text: str, max_chars: int) -> str:
    text = collapse_whitespace(text)
    if max_chars <= 0 or len(text) <= max_chars:
        return text

    cut = text[:max_chars]
    last_stop = max(cut.rfind(". "), cut.rfind("; "), cut.rfind(": "), cut.rfind("! "), cut.rfind("? "))
    if last_stop >= int(max_chars * 0.65):
        return cut[: last_stop + 1].strip()
    return cut.rstrip() + "..."


def count_words(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text, flags=re.UNICODE))


# ---------------------------------------------------------------------
# Evidence lookup and formatting
# ---------------------------------------------------------------------


def evidence_lookup(normalized: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    items = normalized.get("items") or []
    lookup: Dict[str, Dict[str, Any]] = {}
    for item in items:
        if not isinstance(item, dict):
            continue
        evidence_id = safe_str(item.get("evidence_id"))
        if evidence_id:
            lookup[evidence_id] = item
    return lookup


def graph_ref_line(item: Dict[str, Any]) -> str:
    graph_ref = item.get("graph_ref") or {}
    if not isinstance(graph_ref, dict) or not graph_ref:
        return ""

    source = graph_ref.get("source") or graph_ref.get("source_name") or ""
    relation = graph_ref.get("relation") or graph_ref.get("measure") or ""
    target = graph_ref.get("target") or ""
    source_type = graph_ref.get("source_type") or ""
    target_type = graph_ref.get("target_type") or ""

    if source or relation or target:
        type_note = ""
        if source_type or target_type:
            type_note = f" ({source_type} -> {target_type})"
        return f"Graph edge: {source} --{relation}--> {target}{type_note}"
    return ""


def source_ref_line(item: Dict[str, Any]) -> str:
    source_ref = item.get("source_ref") or {}
    if not isinstance(source_ref, dict):
        return ""

    parts = []
    for key in ["source_name", "document_id", "chunk_id", "file_name", "page_start", "page_end", "url"]:
        value = source_ref.get(key)
        if value:
            parts.append(f"{key}={value}")
    if not parts:
        return ""
    return "Source ref: " + "; ".join(parts)


def format_evidence_item(item: Dict[str, Any], max_chars: int) -> str:
    evidence_id = safe_str(item.get("evidence_id"))
    title = safe_str(item.get("title"))
    backend = safe_str(item.get("evidence_backend"))
    retrieval_mode = safe_str(item.get("retrieval_mode"))
    hybrid_component = safe_str(item.get("hybrid_component"))
    claim = safe_str(item.get("claim"))
    text = truncate_text(safe_str(item.get("text")), max_chars=max_chars)
    flags = item.get("quality_flags") or []

    lines: List[str] = []
    lines.append(f"### Evidence {evidence_id}: {title}")
    lines.append(f"- retrieval_mode: {retrieval_mode}")
    lines.append(f"- evidence_backend: {backend}")
    if hybrid_component:
        lines.append(f"- hybrid_component: {hybrid_component}")
    if claim:
        lines.append(f"- claim: {claim}")

    graph_line = graph_ref_line(item)
    if graph_line:
        lines.append(f"- {graph_line}")

    source_line = source_ref_line(item)
    if source_line:
        lines.append(f"- {source_line}")

    if flags:
        lines.append(f"- quality_flags: {', '.join(safe_str(flag) for flag in flags)}")

    lines.append("")
    lines.append("Evidence text:")
    lines.append("<<<")
    lines.append(text)
    lines.append(">>>")
    lines.append("")
    return "\n".join(lines)


def build_block_evidence_text(
    block: Dict[str, Any],
    lookup: Dict[str, Dict[str, Any]],
    max_chars_per_item: int,
) -> str:
    lines: List[str] = []
    evidence_ids = block.get("evidence_ids") or []
    for evidence_id in evidence_ids:
        item = lookup.get(evidence_id)
        if not item:
            lines.append(f"### Evidence {evidence_id}: MISSING FROM NORMALIZED EVIDENCE")
            lines.append("")
            continue
        lines.append(format_evidence_item(item, max_chars=max_chars_per_item))
    return "\n".join(lines).strip()


# ---------------------------------------------------------------------
# Prompt construction
# ---------------------------------------------------------------------


def mode_specific_guidance(retrieval_mode: str) -> str:
    if retrieval_mode == "vector":
        return """\
Vector RAG guidance:
- The evidence consists of source/manifest passages.
- Use these passages as the factual grounding for the chapter.
- Prioritize concrete source statements over general phrasing.
- Do not infer graph-like relationships unless explicitly supported by the evidence.
"""

    if retrieval_mode == "graph":
        return """\
Graph RAG guidance:
- The evidence consists of Knowledge Graph relationships and supporting snippets.
- Use graph edges to structure the narrative around indicators, concepts, institutions, and relationships.
- Do not overstate a graph edge as causal unless the relation or evidence supports causality.
- If a graph edge is broad, use cautious wording.
- Do not invent source details beyond the graph evidence and snippets.
"""

    if retrieval_mode == "hybrid":
        return """\
Hybrid RAG guidance:
- Use graph evidence to organize the chapter's economic storyline and identify the main relationships.
- Use vector/source evidence for textual grounding, detail, and nuance.
- When graph and vector evidence overlap, prefer the vector/source text for wording and the graph edge for structure.
- If graph evidence and vector evidence appear in tension, use cautious wording and do not resolve the tension with outside knowledge.
"""

    return """\
General RAG guidance:
- Use only the supplied evidence.
- Preserve traceability and avoid unsupported claims.
"""


def build_prompt(
    normalized: Dict[str, Any],
    plan: Dict[str, Any],
    language: str,
    target_words_min: int,
    target_words_max: int,
    max_chars_per_evidence_item: int,
    require_evidence_markers: bool,
) -> str:
    chapter_id = safe_str(plan.get("chapter_id") or normalized.get("chapter_id"))
    retrieval_mode = safe_str(plan.get("retrieval_mode") or normalized.get("retrieval_mode"))
    quarter = safe_str(plan.get("quarter") or normalized.get("quarter"))
    target_geography = safe_str(plan.get("target_geography") or normalized.get("target_geography"))
    lookup = evidence_lookup(normalized)

    marker_instruction = """
Evidence markers:
- At the end of each paragraph, include the evidence IDs used in square brackets, e.g. [E0001, E0007].
- Do not cite evidence IDs that were not supplied for that block.
- If a paragraph is a transition and uses no specific evidence, mark it [transition].
""" if require_evidence_markers else """
Evidence markers:
- Do not include visible citations in the prose.
- Still use only the evidence IDs supplied in the plan.
"""

    lines: List[str] = []
    lines.append("# Controlled Economic Bulletin section drafting")
    lines.append("")
    lines.append("You are an institutional economic editor drafting an Economic Bulletin chapter/section.")
    lines.append("")
    lines.append("## Task")
    lines.append("")
    lines.append(f"Draft the `{chapter_id}` chapter/section in {language}.")
    lines.append(f"Target geography: {target_geography}.")
    lines.append(f"Reference period / quarter: {quarter}.")
    lines.append(f"Retrieval mode: `{retrieval_mode}`.")
    lines.append(f"Target length: {target_words_min}-{target_words_max} words.")
    lines.append("")
    lines.append("## Non-negotiable factual constraints")
    lines.append("")
    lines.append("- Use only the supplied evidence.")
    lines.append("- Do not add facts, numbers, dates, institutions, forecasts, policy claims, or causal claims not supported by the evidence.")
    lines.append("- Preserve uncertainty, qualifications, and cautious language.")
    lines.append("- Do not strengthen causal language unless the evidence supports causality.")
    lines.append("- If evidence is weak, generic, or noisy, write cautiously or omit it.")
    lines.append("- Do not use outside knowledge.")
    lines.append("- Do not mention the retrieval system, vector database, graph database, Neo4j, or RAG in the final chapter text.")
    lines.append("")
    lines.append("## Style requirements")
    lines.append("")
    lines.append("- Clear, institutional, business-oriented English.")
    lines.append("- Smooth paragraph flow and informative transitions.")
    lines.append("- Avoid bullet-point style unless needed for clarity.")
    lines.append("- Avoid journalistic or promotional language.")
    lines.append("- Write as a coherent Economic Bulletin chapter, not as an evidence summary.")
    lines.append("")
    lines.append("## Retrieval-mode guidance")
    lines.append("")
    lines.append(mode_specific_guidance(retrieval_mode))
    lines.append("")
    lines.append("## Evidence-use rules")
    lines.append("")
    lines.append(marker_instruction.strip())
    lines.append("")
    lines.append("## Planned chapter structure and evidence")
    lines.append("")

    for block in plan.get("blocks", []):
        evidence_ids = block.get("evidence_ids") or []
        if not evidence_ids:
            # Empty blocks are included in the plan for transparency but should
            # not force the LLM to invent unsupported content.
            continue

        lines.append(f"# Block: {block.get('title')}")
        lines.append("")
        lines.append(f"Block ID: `{block.get('block_id')}`")
        lines.append(f"Writing goal: {block.get('writing_goal') or block.get('description') or ''}")
        lines.append(f"Allowed evidence IDs for this block: {', '.join(evidence_ids)}")
        lines.append("")
        lines.append("Block evidence:")
        lines.append("")
        lines.append(build_block_evidence_text(block, lookup, max_chars_per_item=max_chars_per_evidence_item))
        lines.append("")

    lines.append("## Output instructions")
    lines.append("")
    lines.append("Output only the drafted chapter/section in Markdown.")
    lines.append("Use headings and subheadings where useful, but do not create an excessive number of sections.")
    lines.append("Do not include a methodology note, prompt commentary, or evidence appendix.")
    lines.append("Do not say that you are using evidence IDs except through the required markers.")
    lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------
# Ollama call
# ---------------------------------------------------------------------


def call_ollama(
    prompt: str,
    model: str,
    ollama_url: str,
    temperature: float,
    top_p: float,
    repeat_penalty: float,
    num_ctx: Optional[int],
    timeout_seconds: int,
) -> str:
    options: Dict[str, Any] = {
        "temperature": temperature,
        "top_p": top_p,
        "repeat_penalty": repeat_penalty,
    }
    if num_ctx:
        options["num_ctx"] = num_ctx

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": options,
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        ollama_url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as response:
            body = response.read().decode("utf-8")
    except urllib.error.URLError as exc:
        raise RuntimeError(
            f"Failed to call Ollama at {ollama_url}. Is Ollama running and is model '{model}' available? Original error: {exc}"
        ) from exc

    try:
        result = json.loads(body)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Ollama returned non-JSON response: {body[:500]}") from exc

    if "response" not in result:
        raise RuntimeError(f"Ollama response did not contain a 'response' field: {result}")

    return safe_str(result["response"]).strip()


# ---------------------------------------------------------------------
# Manifest and validation
# ---------------------------------------------------------------------


def build_manifest(
    args: argparse.Namespace,
    normalized: Dict[str, Any],
    plan: Dict[str, Any],
    prompt: str,
    draft: str,
    started_at: str,
    finished_at: str,
) -> Dict[str, Any]:
    return {
        "created_at_utc": finished_at,
        "started_at_utc": started_at,
        "finished_at_utc": finished_at,
        "script": "draft_section.py",
        "schema_version": "draft_run_v2",
        "chapter_id": plan.get("chapter_id") or normalized.get("chapter_id"),
        "retrieval_mode": plan.get("retrieval_mode") or normalized.get("retrieval_mode"),
        "quarter": plan.get("quarter") or normalized.get("quarter"),
        "target_geography": plan.get("target_geography") or normalized.get("target_geography"),
        "model": args.model,
        "ollama_url": args.ollama_url,
        "parameters": {
            "temperature": args.temperature,
            "top_p": args.top_p,
            "repeat_penalty": args.repeat_penalty,
            "num_ctx": args.num_ctx,
        },
        "target_words": {
            "min": args.target_words_min,
            "max": args.target_words_max,
        },
        "inputs": {
            "evidence": str(args.evidence),
            "evidence_sha256": sha256_file(args.evidence),
            "plan": str(args.plan),
            "plan_sha256": sha256_file(args.plan),
        },
        "outputs": {
            "draft": str(args.output),
            "prompt": str(args.prompt_out) if args.prompt_out else None,
            "manifest": str(args.manifest_out) if args.manifest_out else None,
        },
        "counts": {
            "prompt_chars": len(prompt),
            "draft_chars": len(draft),
            "draft_words": count_words(draft),
            "selected_evidence_items": (plan.get("summary") or {}).get("selected_evidence_items"),
            "available_evidence_items": (plan.get("summary") or {}).get("available_evidence_items"),
        },
    }


def warn_about_word_budget(draft: str, min_words: int, max_words: int) -> Optional[str]:
    words = count_words(draft)
    if words < min_words:
        return f"Draft is below target word budget: {words} < {min_words}"
    if words > max_words:
        return f"Draft is above target word budget: {words} > {max_words}"
    return None


# ---------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Draft a chapter/section from a RAG section plan.")
    parser.add_argument("--evidence", required=True, type=Path, help="Normalized evidence JSON")
    parser.add_argument("--plan", required=True, type=Path, help="Section plan JSON")
    parser.add_argument("--output", required=True, type=Path, help="Output drafted section Markdown")
    parser.add_argument("--prompt-out", type=Path, default=None, help="Optional path to save the exact LLM prompt")
    parser.add_argument("--manifest-out", type=Path, default=None, help="Optional path to save run manifest JSON")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Ollama model name. Default: {DEFAULT_MODEL}")
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA_URL, help=f"Ollama generate API URL. Default: {DEFAULT_OLLAMA_URL}")
    parser.add_argument("--temperature", type=float, default=DEFAULT_TEMPERATURE, help="Sampling temperature. Default: 0")
    parser.add_argument("--top-p", type=float, default=DEFAULT_TOP_P, help="Top-p sampling. Default: 1")
    parser.add_argument("--repeat-penalty", type=float, default=DEFAULT_REPEAT_PENALTY, help="Repeat penalty. Default: 1.05")
    parser.add_argument("--num-ctx", type=int, default=None, help="Optional Ollama context window")
    parser.add_argument("--timeout-seconds", type=int, default=DEFAULT_TIMEOUT_SECONDS, help="HTTP timeout per Ollama call")
    parser.add_argument("--language", default="English", help="Draft language. Default: English")
    parser.add_argument("--target-words-min", type=int, default=1200, help="Minimum target word count")
    parser.add_argument("--target-words-max", type=int, default=1800, help="Maximum target word count")
    parser.add_argument("--max-chars-per-evidence-item", type=int, default=DEFAULT_MAX_EVIDENCE_CHARS, help="Maximum chars per evidence item in prompt")
    parser.add_argument(
        "--no-evidence-markers",
        action="store_true",
        help="Do not ask the model to include visible evidence ID markers in the draft",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Only build the prompt and manifest; do not call the model",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    started_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    normalized = read_json(args.evidence)
    plan = read_json(args.plan)
    if not isinstance(normalized, dict):
        raise SystemExit(f"Evidence must be a JSON object: {args.evidence}")
    if not isinstance(plan, dict):
        raise SystemExit(f"Plan must be a JSON object: {args.plan}")

    prompt = build_prompt(
        normalized=normalized,
        plan=plan,
        language=args.language,
        target_words_min=args.target_words_min,
        target_words_max=args.target_words_max,
        max_chars_per_evidence_item=args.max_chars_per_evidence_item,
        require_evidence_markers=not args.no_evidence_markers,
    )

    if args.prompt_out:
        write_text(args.prompt_out, prompt + "\n")

    if args.dry_run:
        finished_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        draft = ""
        if args.manifest_out:
            write_json(
                args.manifest_out,
                build_manifest(
                    args=args,
                    normalized=normalized,
                    plan=plan,
                    prompt=prompt,
                    draft=draft,
                    started_at=started_at,
                    finished_at=finished_at,
                ),
            )
        print(f"Dry run complete. Prompt chars: {len(prompt)}")
        if args.prompt_out:
            print(f"Prompt written to {args.prompt_out}")
        return

    print(f"Calling model {args.model} for retrieval_mode={plan.get('retrieval_mode')}")
    draft = call_ollama(
        prompt=prompt,
        model=args.model,
        ollama_url=args.ollama_url,
        temperature=args.temperature,
        top_p=args.top_p,
        repeat_penalty=args.repeat_penalty,
        num_ctx=args.num_ctx,
        timeout_seconds=args.timeout_seconds,
    )

    write_text(args.output, draft + "\n")

    finished_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    if args.manifest_out:
        write_json(
            args.manifest_out,
            build_manifest(
                args=args,
                normalized=normalized,
                plan=plan,
                prompt=prompt,
                draft=draft,
                started_at=started_at,
                finished_at=finished_at,
            ),
        )

    warning = warn_about_word_budget(draft, args.target_words_min, args.target_words_max)
    print(f"Wrote draft to {args.output}")
    print(f"Draft words: {count_words(draft)}")
    if warning:
        print(f"WARNING: {warning}")
    if args.prompt_out:
        print(f"Prompt written to {args.prompt_out}")
    if args.manifest_out:
        print(f"Manifest written to {args.manifest_out}")


if __name__ == "__main__":
    main()

