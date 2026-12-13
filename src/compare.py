"""Compare two evaluation runs and write a markdown delta table.

Usage:
    python -m src.compare --a baseline --b v2
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

RESULTS = Path("evals/results")

ROWS = [
    ("questions", "Questions", ""),
    ("answered", "Answered", ""),
    ("abstained", "Abstained", ""),
    ("out_of_scope_abstention_pct", "Out-of-scope abstention %", "up"),
    ("false_abstention_pct", "False abstention %", "down"),
    ("citation_rejection_rate_pct", "Citation rejection %", "down"),
    ("retrieval_hit_rate_pct", "Retrieval hit rate %", "up"),
    ("latency_p50_s", "Latency p50 (s)", "down"),
    ("latency_p95_s", "Latency p95 (s)", "down"),
    ("mean_overlap_f1", "Mean token overlap (proxy)", "up"),
]


def load(tag: str) -> dict:
    path = RESULTS / f"run-{tag}.json"
    if not path.exists():
        raise SystemExit(f"No summary for run '{tag}' ({path})")
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Diff two evaluation runs.")
    parser.add_argument("--a", default="baseline")
    parser.add_argument("--b", default="v2")
    args = parser.parse_args()

    old, new = load(args.a), load(args.b)
    lines = [
        f"# Evaluation comparison — `{args.a}` → `{args.b}`",
        "",
        f"| Metric | {args.a} | {args.b} | Change |",
        "|---|---|---|---|",
    ]

    for key, label, direction in ROWS:
        before, after = old.get(key), new.get(key)
        if before is None or after is None:
            continue
        try:
            delta = round(float(after) - float(before), 2)
        except (TypeError, ValueError):
            delta = "—"
        arrow = ""
        if isinstance(delta, (int, float)):
            if delta == 0:
                arrow = ""
            elif direction == "down":
                arrow = " ✅" if delta < 0 else " ⚠️"
            elif direction == "up":
                arrow = " ✅" if delta > 0 else " ⚠️"
            delta = f"{delta:+}"
        lines.append(f"| {label} | {before} | {after} | {delta}{arrow} |")

    lines += [
        "",
        "## By category (false abstention)",
        "",
        f"| Category | {args.a} abstained | {args.b} abstained |",
        "|---|---|---|",
    ]
    for category in sorted(set(old.get("by_category", {})) | set(new.get("by_category", {}))):
        a = old.get("by_category", {}).get(category, {})
        b = new.get("by_category", {}).get(category, {})
        lines.append(
            f"| {category} | {a.get('abstained', '—')}/{a.get('n', '—')} | "
            f"{b.get('abstained', '—')}/{b.get('n', '—')} |"
        )

    lines += [
        "",
        "> False abstention matters as much as out-of-scope abstention: a tool that",
        "> refuses everything scores perfectly on refusal and is useless.",
    ]

    out = RESULTS / "comparison.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nwritten to {out}")


if __name__ == "__main__":
    main()
