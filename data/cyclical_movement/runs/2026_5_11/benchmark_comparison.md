# RAG benchmark comparison

This table compares the vector, graph, and hybrid RAG drafts using deterministic verification metrics.

The scores are not a substitute for human factual review. They summarize traceability, coverage, structure, and a simple length/citation-based editorial proxy.

## Summary table

| system | draft_word_count | evidence_items_selected | evidence_items_used | valid_evidence_markers | invalid_evidence_markers | planned_evidence_coverage_ratio | paragraph_citation_coverage_ratio | coverage_score | traceability_score | structure_score | business_style_score | overall_score | verification_status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Vector RAG | 497 | 14 | 12 | 14 | 0 | 0.7857 | 0.4737 | 61.88 | 81.0 | 80.0 | 58.21 | 70.56 | warning |
| Graph RAG | 371 | 9 | 9 | 13 | 0 | 1.0 | 0.7778 | 79.64 | 93.33 | 100.0 | 66.14 | 84.79 | warning |
| Hybrid RAG | 889 | 17 | 14 | 37 | 0 | 0.8235 | 0.9167 | 86.92 | 94.85 | 100.0 | 92.92 | 92.86 | warning |

## Notes

### Vector RAG

No invalid evidence markers. Used 12/14 planned evidence items. Draft is short and may be narratively thin. Moderate or weak paragraph citation coverage. 10 uncited non-heading paragraph(s). Vector RAG emphasizes textual/source grounding.

### Graph RAG

No invalid evidence markers. Used 9/9 planned evidence items. Draft is short and may be narratively thin. Good paragraph citation coverage. 2 uncited non-heading paragraph(s). Graph RAG shows plan discipline but may be thinner narratively.

### Hybrid RAG

No invalid evidence markers. Used 14/17 planned evidence items. Draft has moderate length. High paragraph citation coverage. 1 uncited non-heading paragraph(s). Hybrid RAG combines graph structure with textual grounding.

## Full metric rows

### Vector RAG

| Metric | Value |
|---|---:|
| `system` | Vector RAG |
| `chapter_id` | cyclical_movement |
| `retrieval_mode` | vector |
| `evidence_items_available` | 17 |
| `evidence_items_selected` | 14 |
| `evidence_items_used` | 12 |
| `draft_word_count` | 497 |
| `paragraph_count` | 19 |
| `non_heading_paragraph_count` | 19 |
| `uncited_non_heading_paragraphs` | 10 |
| `marker_occurrences` | 14 |
| `valid_evidence_markers` | 14 |
| `invalid_evidence_markers` | 0 |
| `invalid_evidence_ids` | 0 |
| `out_of_plan_evidence_ids` | 1 |
| `available_evidence_coverage_ratio` | 0.7059 |
| `planned_evidence_coverage_ratio` | 0.7857 |
| `paragraph_citation_coverage_ratio` | 0.4737 |
| `unsupported_claims` |  |
| `factual_drift_issues` |  |
| `coverage_score` | 61.88 |
| `traceability_score` | 81.0 |
| `structure_score` | 80.0 |
| `business_style_score` | 58.21 |
| `overall_score` | 70.56 |
| `verification_status` | warning |

Notes:

No invalid evidence markers. Used 12/14 planned evidence items. Draft is short and may be narratively thin. Moderate or weak paragraph citation coverage. 10 uncited non-heading paragraph(s). Vector RAG emphasizes textual/source grounding.

### Graph RAG

| Metric | Value |
|---|---:|
| `system` | Graph RAG |
| `chapter_id` | cyclical_movement |
| `retrieval_mode` | graph |
| `evidence_items_available` | 40 |
| `evidence_items_selected` | 9 |
| `evidence_items_used` | 9 |
| `draft_word_count` | 371 |
| `paragraph_count` | 13 |
| `non_heading_paragraph_count` | 9 |
| `uncited_non_heading_paragraphs` | 2 |
| `marker_occurrences` | 13 |
| `valid_evidence_markers` | 13 |
| `invalid_evidence_markers` | 0 |
| `invalid_evidence_ids` | 0 |
| `out_of_plan_evidence_ids` | 0 |
| `available_evidence_coverage_ratio` | 0.225 |
| `planned_evidence_coverage_ratio` | 1.0 |
| `paragraph_citation_coverage_ratio` | 0.7778 |
| `unsupported_claims` |  |
| `factual_drift_issues` |  |
| `coverage_score` | 79.64 |
| `traceability_score` | 93.33 |
| `structure_score` | 100.0 |
| `business_style_score` | 66.14 |
| `overall_score` | 84.79 |
| `verification_status` | warning |

Notes:

No invalid evidence markers. Used 9/9 planned evidence items. Draft is short and may be narratively thin. Good paragraph citation coverage. 2 uncited non-heading paragraph(s). Graph RAG shows plan discipline but may be thinner narratively.

### Hybrid RAG

| Metric | Value |
|---|---:|
| `system` | Hybrid RAG |
| `chapter_id` | cyclical_movement |
| `retrieval_mode` | hybrid |
| `evidence_items_available` | 57 |
| `evidence_items_selected` | 17 |
| `evidence_items_used` | 14 |
| `draft_word_count` | 889 |
| `paragraph_count` | 20 |
| `non_heading_paragraph_count` | 12 |
| `uncited_non_heading_paragraphs` | 1 |
| `marker_occurrences` | 37 |
| `valid_evidence_markers` | 37 |
| `invalid_evidence_markers` | 0 |
| `invalid_evidence_ids` | 0 |
| `out_of_plan_evidence_ids` | 0 |
| `available_evidence_coverage_ratio` | 0.2456 |
| `planned_evidence_coverage_ratio` | 0.8235 |
| `paragraph_citation_coverage_ratio` | 0.9167 |
| `unsupported_claims` |  |
| `factual_drift_issues` |  |
| `coverage_score` | 86.92 |
| `traceability_score` | 94.85 |
| `structure_score` | 100.0 |
| `business_style_score` | 92.92 |
| `overall_score` | 92.86 |
| `verification_status` | warning |

Notes:

No invalid evidence markers. Used 14/17 planned evidence items. Draft has moderate length. High paragraph citation coverage. 1 uncited non-heading paragraph(s). Hybrid RAG combines graph structure with textual grounding.
