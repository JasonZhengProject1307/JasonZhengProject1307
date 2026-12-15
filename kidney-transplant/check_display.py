"""Standalone reconstruction of a model-to-interface consistency check.

Use synthetic keys only. Both tables contain sample, model and probability.
"""
import csv
import math
import sys


def indexed(rows):
    values = {}
    for row in rows:
        key = row["sample"].strip(), row["model"].strip()
        if not all(key) or key in values:
            raise ValueError("Missing or duplicate identifier")
        value = float(row["probability"])
        if not 0 <= value <= 1:
            raise ValueError("Invalid probability")
        values[key] = value
    return values


def compare(reference, display):
    expected, actual = indexed(reference), indexed(display)
    if not expected:
        raise ValueError("No reference rows")
    for key in sorted(expected.keys() | actual.keys()):
        if key not in actual:
            yield key, "missing"
        elif key not in expected:
            yield key, "unexpected"
        elif not math.isclose(expected[key], actual[key], abs_tol=0.0005, rel_tol=0):
            yield key, "value differs"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Pass reference.csv and display.csv")
    with open(sys.argv[1], newline="") as a, open(sys.argv[2], newline="") as b:
        errors = list(compare(csv.DictReader(a), csv.DictReader(b)))
    print(f"{len(errors)} discrepancies")
    for key, reason in errors:
        print(*key, reason)
    sys.exit(bool(errors))
