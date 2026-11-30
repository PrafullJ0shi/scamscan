from scamscan.text import normalise, tokenize


def test_placeholders():
    t = tokenize("WIN £1000 now! Call 09061701461 or visit www.prize.com")
    assert "xmoneyx" in t and "xlongnumx" in t and "xurlx" in t and "!" in t
    assert "win" in t and "now" in t


def test_rupee_prefix_only_before_digits():
    assert "xmoneyx" in normalise("Pay Rs 25 now")
    assert "xmoneyx" not in normalise("the rs club")


def test_short_numbers():
    assert tokenize("meet at 6") == ["meet", "at", "xnumx"]


def test_empty():
    assert tokenize("") == []
