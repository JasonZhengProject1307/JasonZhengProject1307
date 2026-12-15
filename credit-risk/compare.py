"""Summarise recorded model results without retraining."""
import csv
from pathlib import Path


def main():
    with Path(__file__).with_name("scores.csv").open(encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    for metric in ("roc_auc", "pr_auc"):
        ranked = sorted(rows, key=lambda row: float(row[metric]), reverse=True)
        print(metric.upper().replace("_", "-"))
        for row in ranked:
            print(f"{float(row[metric]):.3f}  {row['model']}")


if __name__ == "__main__":
    main()
