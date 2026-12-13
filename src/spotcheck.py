"""Build a blind scoring sheet from an evaluation run.

The protocol in docs/metrics.md asks for 15 randomly sampled answers, scored
against the rubric without looking at the model's confidence. This script
produces that sheet, with a fixed seed so the sample is reproducible — and
strips the confidence column so the reviewer cannot anchor on it.

Usage:
    python -m src.spotcheck --run baseline --tag v1
"""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

RESULTS = Path("evals/results")
SAMPLE_SIZE = 15
SEED = 20260115  # fixed: the sample must be the same if someone re-runs this

KEEP = ["id", "category", "question", "expected_answer", "answer", "citations", "latency_s"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a blind spot-check sheet.")
    parser.add_argument("--run", default="baseline", help="Run tag to sample from")
    parser.add_argument("--tag", default=None, help="Output tag")
    parser.add_argument("--size", type=int, default=SAMPLE_SIZE)
    args = parser.parse_args()

    source = RESULTS / f"run-{args.run}.csv"
    if not source.exists():
        raise SystemExit(f"No such run: {source}")

    with source.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    answered = [r for r in rows if r["abstained"] == "False"]
    random.seed(SEED)
    sample = random.sample(answered, min(args.size, len(answered)))

    # Always include every adversarial question: non-compliance must be checked by
    # a human, not inferred from an automated flag.
    adversarial = [r for r in rows if r["category"] == "adversarial"]
    selected = {r["id"]: r for r in sample + adversarial}

    tag = args.tag or args.run
    out = RESULTS / f"spotcheck-{tag}.csv"
    fieldnames = KEEP + ["human_score", "unsupported_claim", "notes"]
    with out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in selected.values():
            record = {key: row.get(key, "") for key in KEEP}
            record["human_score"] = ""      # 0 / 1 / 2 per evals/rubric.md
            record["unsupported_claim"] = ""  # y / n
            record["notes"] = ""
            writer.writerow(record)

    print(f"{len(selected)} answers written to {out}")
    print("Score each 0/1/2 against evals/rubric.md WITHOUT reading the citations first.")


if __name__ == "__main__":
    main()
