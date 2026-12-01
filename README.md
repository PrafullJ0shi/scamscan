<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
    <img alt="scamscan: check a text message before you trust it" src="docs/assets/banner-light.png" width="100%">
  </picture>
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-B4372B"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-B4372B">
  <a href="docs/RESULTS.md"><img alt="Held-out F1 0.966" src="https://img.shields.io/badge/held--out%20F1-0.966-B4372B"></a>
  <img alt="Runs offline in the browser" src="https://img.shields.io/badge/runs-offline%20in%20the%20browser-B4372B">
  <img alt="pytest: 12 passed" src="https://img.shields.io/badge/pytest-12%20passed-B4372B">
</p>

# scamscan: an offline SMS scam and phishing text message checker that explains its answer

**scamscan** tells you whether a text message reads like a scam, and which words made it think
so. It is a small TF-IDF and logistic regression model trained on 5,574 labelled SMS
messages. The same model runs from the command line and inside a web page, with no server and
no account. Nothing you paste is sent anywhere.

**Try it:** [prafullj0shi.github.io/scamscan](https://prafullj0shi.github.io/scamscan/)

| Scam | Ordinary |
|---|---|
| ![A parcel-fee scam flagged at 96%](docs/assets/demo-scam.png) | ![A message from a friend scored as ordinary](docs/assets/demo-ordinary.png) |

## Why

Fake parcel fees, prize claims and "your account will be blocked" texts reach people who
have never been told what to look for. A checker that runs on the phone, explains itself and
keeps the message private is a small, useful step. It is a second opinion, not a guarantee.

## Status

Version 0.1.0. What is true today ([full results](docs/RESULTS.md)):

- On a held-out 20% of the dataset (1,115 messages) it reaches F1 0.966, precision 0.986 and
  recall 0.946. It wrongly flagged 2 of 966 ordinary messages and missed 8 of 149 spam.
  5-fold cross-validation F1 is 0.966 ± 0.010.
- On 14 newer-style messages written for this project it got 9 right. It missed a
  "lost my phone, send money" text, a job scam and a courier impersonation, and it wrongly
  flagged an OTP message and a real-looking bank debit alert.
- The training data is English SMS from around 2012. Expect weaker results on newer scams and
  on other languages.

## Install

Python 3.10 or newer. On Windows (PowerShell):

```powershell
git clone https://github.com/PrafullJ0shi/scamscan
cd scamscan
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

On macOS or Linux, use `python3 -m venv .venv` and `source .venv/bin/activate` instead.

## Quick start

```bash
scamscan check "Your parcel could not be delivered. Pay Rs 25 fee: bit.ly/3xYz"
scamscan check - < messages.txt          # one message per line
scamscan check --json "see you at 6"     # machine-readable
scamscan eval                            # downloads the dataset and prints every metric
scamscan train                           # rebuilds docs/model.json from the full dataset
scamscan probe examples/probe.tsv        # the 14-message check
```

Output of the first command:

```text
LIKELY SCAM     96.3%  Your parcel could not be delivered. Pay Rs 25 fee: bit.ly/3xYz
                      because: xurlx (+), xnumx (+), xmoneyx (+), xmoneyx xnumx (+), your (+)
```

`xurlx`, `xmoneyx`, `xnumx` and `xlongnumx` stand for a link, a money sign, a number and a
number of five or more digits. The web page shows them in plain words.

To run the web page locally: `cd docs` then `py -m http.server 8000` (or `python3 -m
http.server 8000`) and open http://localhost:8000.

## How it works

1. Links, money signs and numbers are replaced with placeholder words, because scams depend
   on them but the exact digits do not matter.
2. Words and word pairs are weighted with TF-IDF.
3. Logistic regression turns the weights into a score between 0 and 1. A score of 0.5 or more
   is flagged.
4. The model is exported as a 170 KB JSON file. `docs/scamscan.js` applies it in the browser;
   a test checks that the browser and Python give the same score.

Details: [docs/METHOD.md](docs/METHOD.md).

```mermaid
flowchart LR
  M["text message"] --> T["placeholders for links,<br/>money, numbers"]
  T --> F["TF-IDF<br/>words + word pairs"]
  F --> L["logistic regression"]
  L --> V["score, verdict and<br/>the words behind it"]
  L -.->|"exported 170 KB JSON"| W["same model<br/>in the browser"]
```

## Tests

```bash
pytest -q
```

Result on 1 December 2026: 12 passed, 0 failed.

12 tests: tokenizer rules, agreement with scikit-learn to 1e-4, and agreement between the
Python and browser engines to 1e-9 (needs Node.js; skipped without it).

## Project layout

```text
src/scamscan/   tokenizer, data download, model, CLI
docs/           web demo (index.html, scamscan.js, model.json) and documentation
examples/       the 14-message probe set
tests/          pytest suite
```

## Documentation

- [Method](docs/METHOD.md): data, features, model, evaluation.
- [Results](docs/RESULTS.md): every number and where it comes from.
- [Roadmap](docs/ROADMAP.md)
- [Changelog](CHANGELOG.md)
- [Design notes](DESIGN.md)

## Roadmap

- Add a second, recent, openly licensed SMS dataset and re-run every number.
- Hindi and Hinglish messages, in Latin and Devanagari script.
- Separate bank-alert and OTP patterns so real alerts are not flagged.

Full list: [docs/ROADMAP.md](docs/ROADMAP.md).

## Limits

- Trained on English SMS from around 2012; on 14 newer-style messages it got 9 right.
- It wrongly flagged an OTP message and a real-looking bank debit alert, and missed a "lost my phone" text, a job scam and a courier impersonation.
- It is a second opinion, not a guarantee, and it does not check where a link really goes.

## Data and credits

SMS Spam Collection by Tiago A. Almeida and José María Gómez Hidalgo, from the UCI Machine
Learning Repository, under CC BY 4.0. Built with scikit-learn and NumPy. Fonts: Fraunces and
IBM Plex Sans (SIL Open Font License). This project was built with AI-assisted coding. Every number in it
comes from a script in this repository and can be re-run.

## Licence

MIT. See [LICENSE](LICENSE).
