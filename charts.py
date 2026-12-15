"""Build small, accessible SVGs from public aggregate results."""
from pathlib import Path
import csv
from html import escape

ROOT = Path(__file__).resolve().parent


def chart(folder, filename, heading, data):
    height = 70 + 40 * len(data)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {height}" role="img">',
             f'<title>{escape(heading)}</title>',
             '<rect width="100%" height="100%" rx="12" fill="#f1f5f9"/>',
             '<g font-family="Arial,sans-serif" font-size="16" fill="#132c42">',
             f'<text x="22" y="32" font-weight="bold">{escape(heading)}</text>']
    for i, (name, value, label) in enumerate(data):
        y = 66 + 40 * i
        colour = "#08796c" if i == 0 else "#38659c"
        parts.extend([f'<text x="22" y="{y}">{escape(name)}</text>',
                      f'<rect x="248" y="{y-14}" width="{value*390:.2f}" height="16" rx="3" fill="{colour}"/>',
                      f'<text x="732" y="{y}" text-anchor="end">{label}</text>'])
    parts.append('</g></svg>')
    (ROOT / folder / filename).write_text("\n".join(parts) + "\n", encoding="utf-8")


def read(path):
    with (ROOT / path).open() as source:
        return list(csv.DictReader(source))


if __name__ == "__main__":
    models = sorted(read("credit-risk/scores.csv"), key=lambda r: -float(r["pr_auc"]))
    chart("credit-risk", "precision.svg", "Average precision   /   original holdout   /   scale 0–0.20",
          [(r["model"].replace("regression with ", "+ "), float(r["pr_auc"]) / .2, r["pr_auc"]) for r in models])
    chart("safewalk", "evening.svg", "Street score   /   example venue closes at 23:00   /   scale 0–1",
          [(r["hour"], float(r["composite"]), r["composite"]) for r in read("safewalk/night.csv")])
    counts = read("fitbit-analysis/coverage.csv")
    total = sum(int(r["days"]) for r in counts)
    chart("fitbit-analysis", "coverage.svg", f"Daily and minute records   /   {total} participant-days",
          [(r["status"], int(r["days"]) / total, r["days"]) for r in counts])
