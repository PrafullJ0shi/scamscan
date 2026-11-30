"""Download and read the UCI SMS Spam Collection (CC BY 4.0)."""
from __future__ import annotations

import io
import urllib.request
import zipfile
from pathlib import Path

URL = "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip"
DEFAULT_DIR = Path("data/raw")


def fetch(dest: Path = DEFAULT_DIR) -> Path:
    """Download the dataset once and return the path of the tab-separated file."""
    dest.mkdir(parents=True, exist_ok=True)
    path = dest / "SMSSpamCollection"
    if not path.exists():
        with urllib.request.urlopen(URL, timeout=60) as r:
            blob = r.read()
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            path.write_bytes(z.read("SMSSpamCollection"))
    return path


def load(path: Path) -> tuple[list[str], list[int]]:
    """Return (messages, labels) with label 1 for spam and 0 for ham."""
    texts, labels = [], []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        label, _, text = line.partition("\t")
        texts.append(text)
        labels.append(1 if label == "spam" else 0)
    return texts, labels
