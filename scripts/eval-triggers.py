#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""
eval-triggers.py — Load and summarize the skill's trigger evaluation set.

This script does NOT itself call an agent. Running the actual trigger eval
requires an agent client (Claude Code, Cursor, etc.) that can observe skill
invocation. This script handles the pieces that don't need a runtime:

- Validate the JSON structure of evals/trigger_queries.json
- Print a coverage summary (counts by category)
- Export the should-trigger and should-not-trigger sets separately
- Split the set into train/validation (60/40) for description optimization
- Given a results file from an external runner, compute pass rates

Usage:
    # Validate and summarize
    uv run scripts/eval-triggers.py --summary

    # Export train/validation split (seeded for reproducibility)
    uv run scripts/eval-triggers.py --split --out-dir evals/splits

    # Score results from an external runner
    # Results file format: [{"id": "st-en-01", "triggers": 3, "runs": 3}, ...]
    uv run scripts/eval-triggers.py --score results.json

Exit codes:
    0 - Success
    1 - Invalid arguments or file missing
    2 - Validation failed
"""

import argparse
import json
import random
import sys
from pathlib import Path


EVAL_FILE = Path(__file__).resolve().parent.parent / "evals" / "trigger_queries.json"
REQUIRED_KEYS = {"id", "query", "should_trigger", "rationale"}


def load_queries(path: Path) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(f"eval file not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("eval file must be a JSON array")
    return data


def validate(queries: list[dict]) -> list[str]:
    errors = []
    seen_ids = set()
    for i, q in enumerate(queries):
        if not isinstance(q, dict):
            errors.append(f"item {i}: not an object")
            continue
        missing = REQUIRED_KEYS - q.keys()
        if missing:
            errors.append(f"item {i}: missing keys {sorted(missing)}")
            continue
        if not isinstance(q["should_trigger"], bool):
            errors.append(f"item {i} ({q.get('id')}): should_trigger must be bool")
        if q["id"] in seen_ids:
            errors.append(f"item {i}: duplicate id {q['id']!r}")
        seen_ids.add(q["id"])
    return errors


def summarize(queries: list[dict]) -> None:
    pos = [q for q in queries if q["should_trigger"]]
    neg = [q for q in queries if not q["should_trigger"]]
    zh = [q for q in queries if any("\u4e00" <= c <= "\u9fff" for c in q["query"])]
    print(f"Total queries: {len(queries)}")
    print(f"  Should trigger: {len(pos)}")
    print(f"  Should NOT trigger: {len(neg)}")
    print(f"  Containing CJK characters: {len(zh)}")
    print()
    print("Positive IDs:", ", ".join(q["id"] for q in pos))
    print("Negative IDs:", ", ".join(q["id"] for q in neg))


def split(queries: list[dict], train_ratio: float = 0.6, seed: int = 42) -> tuple[list, list]:
    """Split into train/validation while preserving positive/negative balance."""
    rng = random.Random(seed)
    pos = [q for q in queries if q["should_trigger"]]
    neg = [q for q in queries if not q["should_trigger"]]
    rng.shuffle(pos)
    rng.shuffle(neg)
    n_train_pos = round(len(pos) * train_ratio)
    n_train_neg = round(len(neg) * train_ratio)
    train = pos[:n_train_pos] + neg[:n_train_neg]
    val = pos[n_train_pos:] + neg[n_train_neg:]
    rng.shuffle(train)
    rng.shuffle(val)
    return train, val


def score_results(queries: list[dict], results: list[dict], threshold: float = 0.5) -> dict:
    """Given per-query trigger counts, compute pass rate.

    Each result item: {"id": str, "triggers": int, "runs": int}
    A query passes if:
      - should_trigger=True and trigger_rate > threshold
      - should_trigger=False and trigger_rate < threshold
    """
    by_id = {q["id"]: q for q in queries}
    out = {"passed": 0, "failed": 0, "failures": [], "unknown_ids": []}
    for r in results:
        qid = r.get("id")
        if qid not in by_id:
            out["unknown_ids"].append(qid)
            continue
        q = by_id[qid]
        runs = r.get("runs", 0)
        if runs == 0:
            out["failures"].append({"id": qid, "reason": "zero runs"})
            continue
        rate = r.get("triggers", 0) / runs
        expected = q["should_trigger"]
        passed = (rate > threshold) if expected else (rate < threshold)
        if passed:
            out["passed"] += 1
        else:
            out["failed"] += 1
            out["failures"].append({
                "id": qid,
                "expected": expected,
                "trigger_rate": round(rate, 2),
                "query": q["query"][:80],
            })
    total = out["passed"] + out["failed"]
    out["pass_rate"] = round(out["passed"] / total, 2) if total else 0.0
    return out


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Load and analyze behavioral-interview trigger eval queries",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  # Show coverage summary of the trigger eval set
  %(prog)s --summary

  # Split queries 60/40 into train and validation (seeded, reproducible)
  %(prog)s --split --out-dir evals/splits

  # Score external runner results (trigger counts per query)
  # Input format: [{"id": "st-en-01", "triggers": 3, "runs": 3}, ...]
  %(prog)s --score runner-results.json

Note: this script does NOT invoke an agent. Run the actual trigger eval in your
agent client (Claude Code, Cursor, etc.), collect per-query trigger counts,
then pipe them here with --score to compute pass rates.

See evals/README.md for the full description-optimization loop.
""",
    )
    parser.add_argument("--summary", action="store_true", help="Print coverage summary")
    parser.add_argument("--split", action="store_true", help="Write train/validation split files")
    parser.add_argument("--out-dir", default="evals/splits", help="Output directory for --split (default: evals/splits)")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for split (default: 42)")
    parser.add_argument("--train-ratio", type=float, default=0.6, help="Train fraction for --split (default: 0.6)")
    parser.add_argument("--score", metavar="RESULTS", help="Score an external runner's results JSON")
    parser.add_argument("--threshold", type=float, default=0.5, help="Trigger-rate threshold for --score (default: 0.5)")
    parser.add_argument("--file", default=str(EVAL_FILE), help="Override the eval queries file path")

    args = parser.parse_args()

    try:
        queries = load_queries(Path(args.file))
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as e:
        print(f"Error loading eval file: {e}", file=sys.stderr)
        return 1

    errors = validate(queries)
    if errors:
        print("Validation FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 2

    if args.summary:
        summarize(queries)
        return 0

    if args.split:
        train, val = split(queries, args.train_ratio, args.seed)
        out_dir = Path(args.out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "train.json").write_text(
            json.dumps(train, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        (out_dir / "validation.json").write_text(
            json.dumps(val, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"Wrote {len(train)} train + {len(val)} validation queries to {out_dir}/")
        return 0

    if args.score:
        try:
            results = json.loads(Path(args.score).read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error loading results file: {e}", file=sys.stderr)
            return 1
        report = score_results(queries, results, args.threshold)
        print(json.dumps(report, indent=2, ensure_ascii=False))

        # Reject "silently successful" results where nothing was actually
        # scored. Empty results or all-unknown-ids would otherwise exit 0
        # with pass_rate=0.0 — misleading the caller into thinking the
        # eval passed when it really didn't run.
        total_scored = report["passed"] + report["failed"]
        if total_scored == 0:
            print(
                "Error: no queries were scored. "
                "The results file is empty or all IDs are unknown.",
                file=sys.stderr,
            )
            if report["unknown_ids"]:
                print(
                    f"Unknown IDs in results (likely stale file from "
                    f"an older eval set): {report['unknown_ids']}",
                    file=sys.stderr,
                )
            return 1

        # Warn about unknown IDs even when some queries WERE scored —
        # it means the results file is partially stale.
        if report["unknown_ids"]:
            print(
                f"Warning: {len(report['unknown_ids'])} unknown IDs "
                f"in results (likely stale): {report['unknown_ids']}",
                file=sys.stderr,
            )

        return 0 if not report["failed"] else 2

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
