"""Evaluate the Hausa syllabifier against a gold-standard CSV file."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from syllabifier import boundary_positions, syllabify


def vowel_baseline(word: str) -> str:
    """A simple baseline: close every syllable immediately after a vowel."""
    vowels = set("aeiouAEIOU")
    output: list[str] = []
    for index, char in enumerate(word):
        output.append(char)
        if char in vowels and index < len(word) - 1:
            output.append("-")
    return "".join(output)


def score_boundary_sets(gold: set[int], predicted: set[int]) -> tuple[int, int, int]:
    true_positive = len(gold & predicted)
    false_positive = len(predicted - gold)
    false_negative = len(gold - predicted)
    return true_positive, false_positive, false_negative


def safe_divide(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 0.0


def evaluate(path: Path) -> dict[str, object]:
    rows = list(csv.DictReader(path.open(encoding="utf-8-sig")))
    exact = 0
    baseline_exact = 0
    tp = fp = fn = 0
    baseline_tp = baseline_fp = baseline_fn = 0
    errors: list[dict[str, str]] = []

    for row in rows:
        word = row["word"]
        gold = row["gold_syllabified"]
        predicted = syllabify(word).syllabified
        baseline = vowel_baseline(word)

        if predicted == gold:
            exact += 1
        else:
            error = dict(row)
            error["predicted"] = predicted
            errors.append(error)

        if baseline == gold:
            baseline_exact += 1

        gold_boundaries = boundary_positions(gold)
        pred_boundaries = boundary_positions(predicted)
        base_boundaries = boundary_positions(baseline)
        row_tp, row_fp, row_fn = score_boundary_sets(gold_boundaries, pred_boundaries)
        tp += row_tp
        fp += row_fp
        fn += row_fn
        row_tp, row_fp, row_fn = score_boundary_sets(gold_boundaries, base_boundaries)
        baseline_tp += row_tp
        baseline_fp += row_fp
        baseline_fn += row_fn

    precision = safe_divide(tp, tp + fp)
    recall = safe_divide(tp, tp + fn)
    f1 = safe_divide(2 * precision * recall, precision + recall)
    baseline_precision = safe_divide(baseline_tp, baseline_tp + baseline_fp)
    baseline_recall = safe_divide(baseline_tp, baseline_tp + baseline_fn)
    baseline_f1 = safe_divide(
        2 * baseline_precision * baseline_recall,
        baseline_precision + baseline_recall,
    )

    return {
        "items": len(rows),
        "exact_accuracy": safe_divide(exact, len(rows)),
        "boundary_precision": precision,
        "boundary_recall": recall,
        "boundary_f1": f1,
        "baseline_exact_accuracy": safe_divide(baseline_exact, len(rows)),
        "baseline_boundary_precision": baseline_precision,
        "baseline_boundary_recall": baseline_recall,
        "baseline_boundary_f1": baseline_f1,
        "errors": errors,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "csv_path",
        nargs="?",
        default="data/hausa_syllabification_gold_pilot.csv",
        help="CSV with word,gold_syllabified,category,notes columns",
    )
    args = parser.parse_args()
    report = evaluate(Path(args.csv_path))

    print(f"Items: {report['items']}")
    print(f"Exact word accuracy: {report['exact_accuracy']:.3f}")
    print(f"Boundary precision: {report['boundary_precision']:.3f}")
    print(f"Boundary recall: {report['boundary_recall']:.3f}")
    print(f"Boundary F1: {report['boundary_f1']:.3f}")
    print(f"Baseline exact word accuracy: {report['baseline_exact_accuracy']:.3f}")
    print(f"Baseline boundary precision: {report['baseline_boundary_precision']:.3f}")
    print(f"Baseline boundary recall: {report['baseline_boundary_recall']:.3f}")
    print(f"Baseline boundary F1: {report['baseline_boundary_f1']:.3f}")

    if report["errors"]:
        print("\nErrors:")
        for error in report["errors"]:
            print(
                f"- {error['word']}: gold={error['gold_syllabified']} "
                f"predicted={error['predicted']} category={error['category']}"
            )


if __name__ == "__main__":
    main()
