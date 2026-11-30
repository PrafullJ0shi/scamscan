"""Command line: scamscan train | eval | check."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .data import fetch, load
from .model import Checker, evaluate, fit

DEFAULT_MODEL = Path("docs/model.json")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="scamscan", description="Offline SMS scam checker")
    p.add_argument("--version", action="version", version=f"scamscan {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    t = sub.add_parser("train", help="download the dataset, train on all of it, write the model")
    t.add_argument("-o", "--out", type=Path, default=DEFAULT_MODEL)

    e = sub.add_parser("eval", help="held-out test and 5-fold cross-validation, printed as JSON")
    e.add_argument("-o", "--out", type=Path, help="also write the metrics to this file")
    e.add_argument("--seed", type=int, default=42)

    c = sub.add_parser("check", help="score one message (or lines from stdin with -)")
    c.add_argument("text", help="the message, or - to read one message per line from stdin")
    c.add_argument("-m", "--model", type=Path, default=DEFAULT_MODEL)
    c.add_argument("--json", action="store_true", help="print JSON instead of text")

    pr = sub.add_parser("probe", help="score a labelled TSV file (label<TAB>text) and print hits")
    pr.add_argument("file", type=Path)
    pr.add_argument("-m", "--model", type=Path, default=DEFAULT_MODEL)

    a = p.parse_args(argv)
    if a.cmd == "train":
        texts, labels = load(fetch())
        model = fit(texts, labels)
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(json.dumps(model, separators=(",", ":")), encoding="utf-8")
        print(f"wrote {a.out} ({len(model['terms'])} terms, trained on {len(texts)} messages)")
    elif a.cmd == "eval":
        texts, labels = load(fetch())
        m = evaluate(texts, labels, seed=a.seed)
        out = json.dumps(m, indent=2)
        print(out)
        if a.out:
            a.out.write_text(out + "\n", encoding="utf-8")
    elif a.cmd == "check":
        checker = Checker.load(a.model)
        lines = sys.stdin.read().splitlines() if a.text == "-" else [a.text]
        for line in lines:
            if not line.strip():
                continue
            r = checker.check(line)
            if a.json:
                print(json.dumps({"text": line, "score": round(r.score, 4), "scam": r.scam,
                                  "reasons": r.reasons}))
            else:
                verdict = "LIKELY SCAM" if r.scam else "looks ordinary"
                why = ", ".join(f"{w} ({'+' if v > 0 else '-'})" for w, v in r.reasons)
                print(f"{verdict:14} {r.score:6.1%}  {line[:60]}\n{'':22}because: {why}")
    elif a.cmd == "probe":
        checker = Checker.load(a.model)
        right = total = 0
        for line in a.file.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            label, _, text = line.partition("\t")
            r = checker.check(text)
            ok = r.scam == (label == "scam")
            right += ok
            total += 1
            print(f"{'ok ' if ok else 'MISS'} {label:4} {r.score:6.1%}  {text[:70]}")
        print(f"{right}/{total} correct")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
