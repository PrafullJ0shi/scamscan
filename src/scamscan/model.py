"""Train, evaluate, export and apply the scam model.

The exported model is plain JSON (vocabulary, idf, weights, bias), so the same numbers can be
applied in Python without scikit-learn and in the browser.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

from .text import tokenize

THRESHOLD = 0.5


def ngrams(tokens: list[str]) -> list[str]:
    """Unigrams followed by bigrams, joined with a space (same order as scikit-learn)."""
    return tokens + [f"{a} {b}" for a, b in zip(tokens, tokens[1:])]


def _vectorizer():
    from sklearn.feature_extraction.text import TfidfVectorizer

    return TfidfVectorizer(
        tokenizer=tokenize,
        lowercase=False,
        token_pattern=None,
        ngram_range=(1, 2),
        min_df=2,
        max_features=6000,
        sublinear_tf=True,
    )


def _classifier():
    from sklearn.linear_model import LogisticRegression

    return LogisticRegression(C=10.0, class_weight="balanced", max_iter=2000)


def fit(texts: list[str], labels: list[int]) -> dict:
    """Fit the vectorizer and classifier and return the exported JSON model."""
    vec = _vectorizer()
    x = vec.fit_transform(texts)
    clf = _classifier().fit(x, labels)
    vocab = vec.vocabulary_
    terms = sorted(vocab, key=vocab.get)
    return {
        "format": "scamscan-tfidf-logreg/1",
        "terms": terms,
        "idf": [round(float(v), 6) for v in vec.idf_],
        "coef": [round(float(v), 6) for v in clf.coef_[0]],
        "bias": round(float(clf.intercept_[0]), 6),
        "threshold": THRESHOLD,
    }


@dataclass
class Result:
    score: float
    scam: bool
    reasons: list[tuple[str, float]]


class Checker:
    """Apply an exported model with plain Python."""

    def __init__(self, model: dict):
        self.index = {t: i for i, t in enumerate(model["terms"])}
        self.idf = model["idf"]
        self.coef = model["coef"]
        self.bias = model["bias"]
        self.threshold = model.get("threshold", THRESHOLD)

    @classmethod
    def load(cls, path: str | Path) -> "Checker":
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    def features(self, text: str) -> dict[int, float]:
        counts: dict[int, int] = {}
        for g in ngrams(tokenize(text)):
            i = self.index.get(g)
            if i is not None:
                counts[i] = counts.get(i, 0) + 1
        vec = {i: (1.0 + math.log(c)) * self.idf[i] for i, c in counts.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {i: v / norm for i, v in vec.items()}

    def check(self, text: str, top: int = 5) -> Result:
        feats = self.features(text)
        contrib = {i: v * self.coef[i] for i, v in feats.items()}
        z = self.bias + sum(contrib.values())
        score = 1.0 / (1.0 + math.exp(-z))
        terms = list(self.index)
        order = sorted(contrib, key=lambda i: abs(contrib[i]), reverse=True)[:top]
        reasons = [(terms[i], round(contrib[i], 4)) for i in order]
        return Result(score=score, scam=score >= self.threshold, reasons=reasons)


def evaluate(texts: list[str], labels: list[int], seed: int = 42) -> dict:
    """Hold out 20% (stratified), train on the rest, and report test metrics plus 5-fold CV F1."""
    import numpy as np
    from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_score,
                                 recall_score, roc_auc_score)
    from sklearn.model_selection import StratifiedKFold, train_test_split

    xtr, xte, ytr, yte = train_test_split(texts, labels, test_size=0.2, stratify=labels,
                                          random_state=seed)
    checker = Checker(fit(xtr, ytr))
    scores = [checker.check(t).score for t in xte]
    pred = [int(s >= THRESHOLD) for s in scores]
    tn, fp, fn, tp = confusion_matrix(yte, pred).ravel()
    folds = []
    arr_t, arr_y = np.array(texts, dtype=object), np.array(labels)
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=seed).split(arr_t, arr_y):
        c = Checker(fit(list(arr_t[tr]), list(arr_y[tr])))
        p = [int(c.check(t).score >= THRESHOLD) for t in arr_t[te]]
        folds.append(f1_score(arr_y[te], p))
    return {
        "messages": len(texts),
        "spam": int(sum(labels)),
        "test_messages": len(yte),
        "accuracy": round(accuracy_score(yte, pred), 4),
        "precision": round(precision_score(yte, pred), 4),
        "recall": round(recall_score(yte, pred), 4),
        "f1": round(f1_score(yte, pred), 4),
        "roc_auc": round(roc_auc_score(yte, scores), 4),
        "confusion": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
        "cv5_f1_mean": round(float(np.mean(folds)), 4),
        "cv5_f1_std": round(float(np.std(folds)), 4),
        "seed": seed,
    }
