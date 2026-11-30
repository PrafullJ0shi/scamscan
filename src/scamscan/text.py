"""Tokenizer shared by training, the Python checker and the browser demo.

The browser copy lives in docs/app.js and must stay identical; tests/test_parity.py checks it.
"""
from __future__ import annotations

import re

URL_RE = re.compile(r"(https?://\S+|www\.\S+|\b[a-z0-9-]+\.(com|net|org|in|co|ly|me|info|xyz|link)\b\S*)")
MONEY_RE = re.compile(r"[£$€₹]|\brs\.?(?=\s?[0-9])|\binr\b")
LONGNUM_RE = re.compile(r"[0-9]{5,}")
NUM_RE = re.compile(r"[0-9]+")
TOKEN_RE = re.compile(r"[a-z_]+|[!?]")


def normalise(text: str) -> str:
    """Lowercase and replace links, money signs and long numbers with placeholder words."""
    t = text.lower()
    t = URL_RE.sub(" xurlx ", t)
    t = MONEY_RE.sub(" xmoneyx ", t)
    t = LONGNUM_RE.sub(" xlongnumx ", t)
    t = NUM_RE.sub(" xnumx ", t)
    return t


def tokenize(text: str) -> list[str]:
    """Split a message into the words the model sees."""
    return TOKEN_RE.findall(normalise(text))
