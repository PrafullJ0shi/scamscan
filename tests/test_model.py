import json
import math
import shutil
import subprocess
from pathlib import Path

import pytest

from scamscan.model import Checker, fit, ngrams

ROOT = Path(__file__).resolve().parents[1]
TRAIN = [
    ("WINNER! You have won a 1000 cash prize. Call 09061701461 to claim now", 1),
    ("Free entry to win a prize, text WIN to 87121 now", 1),
    ("URGENT your mobile number has won a cash award, call 09050000327", 1),
    ("Claim your free prize now, reply WIN", 1),
    ("Are we still on for lunch tomorrow?", 0),
    ("I will call you when I reach home", 0),
    ("Can you send me the notes from class", 0),
    ("ok see you at 6 then", 0),
]


@pytest.fixture(scope="module")
def tiny():
    texts, labels = zip(*TRAIN)
    return fit(list(texts), list(labels))


def test_export_shape(tiny):
    assert tiny["format"] == "scamscan-tfidf-logreg/1"
    assert len(tiny["terms"]) == len(tiny["idf"]) == len(tiny["coef"])


def test_separates_training_examples(tiny):
    c = Checker(tiny)
    assert c.check("You have won a cash prize, call now to claim").scam
    assert not c.check("see you at lunch tomorrow").scam


def test_matches_sklearn_probabilities():
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from scamscan.model import _classifier, _vectorizer

    texts, labels = zip(*TRAIN)
    vec = _vectorizer()
    x = vec.fit_transform(texts)
    clf = _classifier().fit(x, labels)
    c = Checker(fit(list(texts), list(labels)))
    for t in ["claim your cash prize now", "call me when you reach home", "nothing known here"]:
        want = clf.predict_proba(vec.transform([t]))[0, 1]
        assert math.isclose(c.check(t).score, want, abs_tol=1e-4)


def test_ngrams_order():
    assert ngrams(["a", "b", "c"]) == ["a", "b", "c", "a b", "b c"]


def test_reasons_sorted_by_size(tiny):
    r = Checker(tiny).check("win a free cash prize now")
    sizes = [abs(v) for _, v in r.reasons]
    assert sizes == sorted(sizes, reverse=True)


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_browser_engine_matches_python():
    model = ROOT / "docs" / "model.json"
    probe = [l.split("\t", 1)[1] for l in (ROOT / "examples" / "probe.tsv").read_text(encoding="utf-8").splitlines() if l]
    probe += ["WIN £1000 now!! www.x.com", "Rs.500 cashback", "", "naïve café 12345"]
    js = (
        "const s=require(process.argv[1]);const m=require(process.argv[2]);const c=new s.Checker(m);"
        "const t=JSON.parse(require('fs').readFileSync(0,'utf8'));"
        "console.log(JSON.stringify(t.map(x=>c.check(x).score)));"
    )
    out = subprocess.run(["node", "-e", js, str(ROOT / "docs" / "scamscan.js"), str(model)],
                         input=json.dumps(probe), capture_output=True, text=True, check=True)
    js_scores = json.loads(out.stdout)
    c = Checker.load(model)
    for text, s in zip(probe, js_scores):
        assert math.isclose(c.check(text).score, s, abs_tol=1e-9), text
