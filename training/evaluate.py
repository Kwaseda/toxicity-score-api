"""Reproduce the results table in the README.

Usage: python training/evaluate.py path/to/train.csv

Needs pandas and scikit-learn as well as the API requirements.
"""
import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import precision_recall_fscore_support, roc_auc_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import core_api_refactored as api  # noqa: E402


def load_test_split(csv_path):
    # Same split as the training notebook
    df = pd.read_csv(csv_path)
    _, rest = train_test_split(df, test_size=0.3, random_state=42, stratify=df["toxic"])
    _, test = train_test_split(rest, test_size=0.5, random_state=42, stratify=rest["toxic"])
    return test


def main(csv_path):
    predictor = api.ToxicityPredictor(str(ROOT / "enhanced_toxic_comment_model"))
    predictor.load()
    test = load_test_split(csv_path)
    print(f"Scoring {len(test)} comments on {predictor.device}", flush=True)

    # Raw text and the same code path the API uses
    scores = []
    for i, text in enumerate(test["comment_text"], start=1):
        scores.append(predictor.scores(str(text)))
        if i % 2000 == 0:
            print(f"  {i}", flush=True)
    scores = pd.DataFrame(scores)

    flags = pd.DataFrame({k: scores[k] >= predictor.thresholds[k] for k in predictor.labels})
    truth = test[predictor.labels].reset_index(drop=True).astype(bool)

    print(f"\n{'label':15}{'positives':>10}{'precision':>11}{'recall':>8}{'f1':>7}{'auc':>7}")
    f1s, aucs = [], []
    for label in predictor.labels:
        p, r, f, _ = precision_recall_fscore_support(truth[label], flags[label], average="binary")
        auc = roc_auc_score(truth[label], scores[label])
        f1s.append(f)
        aucs.append(auc)
        print(f"{label:15}{truth[label].sum():>10}{p:>11.3f}{r:>8.3f}{f:>7.3f}{auc:>7.3f}")

    flagged, toxic = flags.any(axis=1), truth.any(axis=1)
    p, r, f, _ = precision_recall_fscore_support(toxic, flagged, average="binary")
    print(f"{'any label':15}{toxic.sum():>10}{p:>11.3f}{r:>8.3f}{f:>7.3f}")
    print(f"\nmacro F1 {sum(f1s) / len(f1s):.3f}, mean ROC AUC {sum(aucs) / len(aucs):.4f}")
    print(f"false alarms {int((flagged & ~toxic).sum())}, missed {int((~flagged & toxic).sum())}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
