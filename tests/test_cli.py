from pathlib import Path

from scamscan.cli import main

MODEL = Path(__file__).resolve().parents[1] / "docs" / "model.json"


def test_check_json(capsys):
    assert main(["check", "--json", "-m", str(MODEL), "You have WON a cash prize! Call 09061701461"]) == 0
    out = capsys.readouterr().out
    assert '"scam": true' in out


def test_check_text(capsys):
    main(["check", "-m", str(MODEL), "see you at lunch"])
    assert "looks ordinary" in capsys.readouterr().out
