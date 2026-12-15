"""Synthetic benchmark. The paper's historical results live in scores.csv."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_recall_curve, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def evaluate(labels, scores, budget):
    """Review the highest scores first. Break ties by original row position."""
    if not 0 < budget <= len(labels):
        raise ValueError("Review budget outside cohort")
    selected = np.argsort(-np.asarray(scores), kind="stable")[:budget]
    hits = int(np.asarray(labels)[selected].sum())
    return (roc_auc_score(labels, scores), average_precision_score(labels, scores),
            hits, hits / budget, hits / sum(labels))


def main():
    x, y = make_classification(n_samples=12000, n_features=16, n_informative=7,
                               weights=[.98, .02], flip_y=0, random_state=42)
    train, test, target, truth = train_test_split(
        x, y, test_size=.25, random_state=42, stratify=y)
    models = {
        "Logistic": make_pipeline(StandardScaler(), LogisticRegression()),
        "Weighted logistic": make_pipeline(
            StandardScaler(), LogisticRegression(class_weight="balanced")),
        "Random forest": RandomForestClassifier(n_estimators=100, random_state=42),
    }
    budget = 100
    fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained")
    print(f"Synthetic holdout: {truth.sum()} positives / {len(truth)} rows")
    print("Model                ROC-AUC     AP    Hits@100   Precision   Recall")
    for (name, model), colour in zip(models.items(), ["#4163ab", "#c26817", "#007969"]):
        model.fit(train, target)
        scores = model.predict_proba(test)[:, 1]
        auc, ap, hits, p, r = evaluate(truth, scores, budget)
        print(f"{name:20} {auc:.3f}    {ap:.3f}   {hits:5}       {p:6.1%}     {r:6.1%}")
        precision, recall, _ = precision_recall_curve(truth, scores)
        ax.step(recall, precision, where="post", color=colour, label=f"{name}   AP {ap:.3f}")
        ax.scatter(r, p, color=colour, edgecolor="white", s=80, zorder=3)
    ax.axhline(truth.mean(), linestyle=":", color="grey", label="Prevalence")
    ax.set(xlabel="Recall", ylabel="Precision", xlim=(0, 1), ylim=(0, 1.03))
    ax.set_title("Synthetic credit risk  /  dots mark the top 100 reviews", loc="left")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(Path(__file__).with_name("benchmark.svg"), metadata={"Date": None})


if __name__ == "__main__":
    main()
