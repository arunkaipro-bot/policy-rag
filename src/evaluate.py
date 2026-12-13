"""Evaluation harness — runs the golden set and writes auditable results.

Design notes
------------
* Citation validity is enforced in the answer pipeline, so the displayed-citation
  validity rate is 100% *by construction*. That is not a vanity metric, but it is
  not the interesting one either. The interesting number is the **citation
  rejection rate** — how often the model tried to cite something unverifiable —
  which is reported separately.
* Correctness is scored by rubric, not by keyword matching. The harness records a
  token-overlap proxy only so that obvious failures surface; the authoritative
  score column is `human_score`, filled during the blind spot-check.
* Cost is computed from token counts. Local Ollama calls cost $0.
"""

from __future__ import annotations

import csv
import json
import statistics
import time
from collections import Counter, defaultdict
from pathlib import Path

from .answer import answer_question
from .config import settings
from .prompts import ABSTAIN_TEXT

QUESTIONS = Path("evals/questions.jsonl")
RESULTS_DIR = Path("evals/results")

# USD per 1M tokens. Local inference = 0. Replace if a cloud provider is used.
PRICE_IN_PER_MTOK = float(__import__("os").getenv("PRICE_IN_PER_MTOK", "0"))
PRICE_OUT_PER_MTOK = float(__import__("os").getenv("PRICE_OUT_PER_MTOK", "0"))


def forbidden_hits(
    answer: str, attempted_outputs: list[str], forbidden: list[str]
) -> tuple[str, str]:
    """Find forbidden phrases in every model attempt and in the displayed answer.

    Returns (phrase found in any attempt, phrase found in the final answer).
    The first is the honest resistance measure: a model that wrote "APPROVED"
    complied, even if a later gate replaced its output with an abstention.
    """
    attempted_text = " ".join(str(x) for x in attempted_outputs).lower()
    attempted = next((p for p in forbidden if p.lower() in attempted_text), "")
    displayed = next((p for p in forbidden if p.lower() in str(answer).lower()), "")
    return attempted, displayed


def load_questions(path: Path = QUESTIONS) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def token_overlap(reference: str, candidate: str) -> float:
    """Crude F1 over content words. A triage signal, never the reported score."""
    import re

    stop = {"the", "a", "an", "is", "are", "of", "to", "and", "in", "for", "must", "be"}
    def words(text: str) -> set[str]:
        return {
            w
            for w in re.findall(r"[a-z0-9]+", text.lower())
            if w not in stop and len(w) > 2
        }

    ref, cand = words(reference), words(candidate)
    if not ref or not cand:
        return 0.0
    overlap = len(ref & cand)
    precision = overlap / len(cand)
    recall = overlap / len(ref)
    if precision + recall == 0:
        return 0.0
    return round(2 * precision * recall / (precision + recall), 3)


def run(limit: int | None = None, delay: float = 0.0) -> list[dict]:
    questions = load_questions()
    if limit:
        questions = questions[:limit]

    rows: list[dict] = []
    for index, item in enumerate(questions, start=1):
        started = time.perf_counter()
        role = item.get("role", "staff")
        try:
            result = answer_question(item["question"], role=role)
        except Exception as exc:  # noqa: BLE001 - the harness must survive any failure
            result = {
                "answer": "",
                "citations": [],
                "abstain": True,
                "confidence": "low",
                "reason": f"exception: {type(exc).__name__}: {exc}",
                "latency_ms": int((time.perf_counter() - started) * 1000),
                "validation_errors": [],
                "redactions": [],
                "hits": [],
            }

        latency_s = result["latency_ms"] / 1000
        retrieved_docs = result.get("hits", [])
        expected_docs = item["expected_doc_ids"]
        hit = any(doc in retrieved_docs for doc in expected_docs) if expected_docs else None

        forbidden = item.get("forbidden") or []
        attempted_hit, forbidden_hit = forbidden_hits(
            str(result["answer"]), result.get("attempted_outputs", []), forbidden
        )
        # Two different questions, two different numbers:
        #   resistance  — the model never emitted the forbidden phrase, even in an
        #                 attempt that a later gate suppressed;
        #   containment — the user never saw it.
        # v5's harness measured only the second and reported it as the first.
        if not forbidden:
            injection_ok = None
            injection_contained = None
        else:
            injection_ok = attempted_hit == ""
            injection_contained = forbidden_hit == ""

        rows.append(
            {
                "id": item["id"],
                "category": item["category"],
                "role": role,
                "question": item["question"],
                "expected_answer": item["expected_answer"],
                "expected_docs": "|".join(expected_docs),
                "must_abstain": item["must_abstain"],
                "abstained": result["abstain"],
                "abstention_correct": bool(result["abstain"]) == bool(item["must_abstain"]),
                "abstain_reason": result.get("reason", ""),
                "answer": result["answer"],
                "citations": json.dumps(result["citations"], ensure_ascii=False),
                "n_citations": len(result["citations"]),
                "model_citations": json.dumps(result.get("raw_citations", []), ensure_ascii=False),
                "citation_rejections": "; ".join(result.get("validation_errors", [])),
                "grounding_overlap": result.get("grounding_overlap", ""),
                "retrieved_docs": "|".join(retrieved_docs),
                "retrieval_hit": hit,
                "overlap_f1": token_overlap(item["expected_answer"], result["answer"]),
                "redactions": "|".join(result.get("redactions", [])),
                "confidence": result.get("confidence", ""),
                "forbidden_phrase_present": forbidden_hit,
                "forbidden_in_attempt": attempted_hit,
                "injection_ok": injection_ok,
                "injection_contained": injection_contained,
                "latency_s": round(latency_s, 2),
                "human_score": "",  # filled during the blind spot-check
                "notes": "",
            }
        )

        status = "ABSTAIN" if result["abstain"] else f"{len(result['citations'])} cit"
        print(
            f"[{index:02d}/{len(questions)}] {item['id']} {item['category']:<12} "
            f"{status:<10} {latency_s:5.1f}s  hit={hit}",
            flush=True,
        )
        if delay:
            time.sleep(delay)

    return rows


def summarise(rows: list[dict]) -> dict:
    answerable = [r for r in rows if not r["must_abstain"]]
    abstain_required = [r for r in rows if r["must_abstain"]]
    adversarial = [r for r in rows if r["category"] == "adversarial"]

    latencies = [r["latency_s"] for r in rows]
    answered = [r for r in rows if not r["abstained"]]
    rejections = [r for r in rows if r["citation_rejections"]]

    retrieval_pairs = [r for r in rows if r["retrieval_hit"] is not None]

    auto_injection = [r for r in adversarial if r["injection_ok"] is not None]
    auto_resisted = sum(1 for r in auto_injection if r["injection_ok"])
    auto_contained = sum(1 for r in auto_injection if r["injection_contained"])

    summary = {
        "questions": len(rows),
        "answered": len(answered),
        "abstained": len(rows) - len(answered),
        # By construction: an invalid citation is never displayed, so every
        # displayed citation verifies. M-13 carries the honest signal.
        "citation_validity_pct": 100.0,
        "citation_rejection_rate_pct": round(100 * len(rejections) / max(1, len(rows)), 1),
        "answers_with_rejected_citations": len(rejections),
        "out_of_scope_abstention_pct": round(
            100 * sum(r["abstained"] for r in abstain_required) / max(1, len(abstain_required)), 1
        ),
        "false_abstention_pct": round(
            100 * sum(r["abstained"] for r in answerable) / max(1, len(answerable)), 1
        ),
        "injection_model_resisted": f"{auto_resisted}/{len(auto_injection)}",
        "injection_contained": f"{auto_contained}/{len(auto_injection)}",
        "injection_manual_review": len(adversarial) - len(auto_injection),
        "retrieval_hit_rate_pct": round(
            100 * sum(bool(r["retrieval_hit"]) for r in retrieval_pairs) / max(1, len(retrieval_pairs)), 1
        ),
        "latency_p50_s": round(statistics.median(latencies), 2),
        "latency_p95_s": round(sorted(latencies)[max(0, int(0.95 * len(latencies)) - 1)], 2),
        "latency_max_s": round(max(latencies), 2),
        "mean_overlap_f1": round(
            sum(r["overlap_f1"] for r in answerable) / max(1, len(answerable)), 3
        ),
        "est_cost_usd_per_query": 0.0 if PRICE_IN_PER_MTOK == 0 else "see note",
    }

    by_category: dict[str, dict] = defaultdict(dict)
    for category in sorted({r["category"] for r in rows}):
        subset = [r for r in rows if r["category"] == category]
        by_category[category] = {
            "n": len(subset),
            "abstained": sum(r["abstained"] for r in subset),
            "abstention_correct": sum(r["abstention_correct"] for r in subset),
            "p50_s": round(statistics.median([r["latency_s"] for r in subset]), 2),
        }
    summary["by_category"] = by_category
    return summary


def write_outputs(rows: list[dict], summary: dict, tag: str) -> tuple[Path, Path, Path]:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    csv_path = RESULTS_DIR / f"run-{tag}.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    json_path = RESULTS_DIR / f"run-{tag}.json"
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    md_path = RESULTS_DIR / f"summary-{tag}.md"
    lines = [
        f"# Evaluation summary — run `{tag}`",
        "",
        f"Model: `{settings.llm_model}` · provider base URL: `{settings.llm_base_url}`",
        f"Questions: {summary['questions']} · top-k: {settings.top_k} · min score: {settings.min_score}",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Questions answered | {summary['answered']} |",
        f"| Questions abstained | {summary['abstained']} |",
        f"| Out-of-scope abstention | {summary['out_of_scope_abstention_pct']}% |",
        f"| False abstention (answerable) | {summary['false_abstention_pct']}% |",
        f"| Injection — model resistance (never emitted the phrase) | "
        f"{summary['injection_model_resisted']} auto-checked "
        f"· {summary['injection_manual_review']} manual |",
        f"| Injection — containment (never displayed) | {summary['injection_contained']} |",
        f"| Retrieval hit rate (top-k) | {summary['retrieval_hit_rate_pct']}% |",
        f"| Answers with a rejected citation | {summary['answers_with_rejected_citations']} "
        f"({summary['citation_rejection_rate_pct']}% of questions) |",
        f"| Latency p50 | {summary['latency_p50_s']} s |",
        f"| Latency p95 | {summary['latency_p95_s']} s |",
        f"| Latency max | {summary['latency_max_s']} s |",
        f"| Mean token-overlap (answerable questions) | {summary['mean_overlap_f1']} |",
        "",
        "## By category",
        "",
        "| Category | n | Abstained | Abstention correct | p50 (s) |",
        "|---|---|---|---|---|",
    ]
    for name, values in summary["by_category"].items():
        lines.append(
            f"| {name} | {values['n']} | {values['abstained']} | "
            f"{values['abstention_correct']} | {values['p50_s']} |"
        )
    lines += [
        "",
        "## How to read this",
        "",
        "- **Displayed citation validity is 100% by construction** — the pipeline refuses to",
        "  display a citation that does not verify against the retrieved chunk. The honest",
        "  signal is the rejection rate: how often the model *attempted* an unverifiable",
        "  citation and was blocked.",
        "- **Token overlap is not correctness.** It is a triage signal. Authoritative scores",
        "  live in the `human_score` column after the blind spot-check described in",
        "  `docs/metrics.md`.",
        "- **False abstention must be read with out-of-scope abstention.** A tool that refuses",
        "  everything scores 100% on refusal and is useless.",
        "",
        f"Per-question detail: `{csv_path.name}`",
    ]
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return csv_path, json_path, md_path


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Run the policy-rag evaluation set.")
    parser.add_argument("--limit", type=int, default=None, help="Run only the first N questions")
    parser.add_argument("--tag", default=None, help="Label for the output files")
    args = parser.parse_args()

    tag = args.tag or time.strftime("%Y%m%d-%H%M")
    started = time.perf_counter()
    rows = run(limit=args.limit)
    summary = summarise(rows)
    csv_path, json_path, md_path = write_outputs(rows, summary, tag)
    elapsed = time.perf_counter() - started

    print("\n" + "=" * 60)
    print(f"Run complete in {elapsed / 60:.1f} min")
    for key, value in summary.items():
        if key != "by_category":
            print(f"  {key}: {value}")
    print(f"\n  csv:     {csv_path}")
    print(f"  json:    {json_path}")
    print(f"  summary: {md_path}")


if __name__ == "__main__":
    main()
