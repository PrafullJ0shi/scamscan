# Method

## Data

The [UCI SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection)
(Almeida and Hidalgo, 2011; CC BY 4.0): 5,574 English SMS messages, 747 labelled spam and
4,827 labelled ham. `scamscan train` and `scamscan eval` download it into `data/raw/` on first
use. The dataset is not stored in this repository.

## Features

1. Lowercase the message.
2. Replace links with `xurlx`, money signs (`£ $ € ₹`, `Rs` before a number, `INR`) with
   `xmoneyx`, numbers of five or more digits with `xlongnumx`, and other numbers with `xnumx`.
   Scams lean heavily on links, amounts and phone numbers, and the exact digits do not matter.
3. Keep runs of letters plus `!` and `?` as tokens.
4. Count single tokens and adjacent pairs, keep pairs seen in at least two messages, and keep
   the 6,000 most frequent. Weight with TF-IDF (`1 + log(count)` times smoothed IDF) and scale
   each message to unit length.

## Model

Logistic regression (scikit-learn, `C=10`, balanced class weights). The exported model is a
JSON file with the vocabulary, IDF values, one weight per term and a bias. The same file is
applied by `scamscan.model.Checker` (plain Python) and by `docs/scamscan.js` (browser).
`tests/test_model.py` checks that the plain-Python scores match scikit-learn and that the
browser scores match Python.

A message is flagged when the score is 0.5 or more. The reasons shown are the five terms whose
weight times TF-IDF value is largest in size for that message.

## Evaluation

`scamscan eval` holds out a stratified 20% (seed 42), trains on the rest, and scores the
held-out part. It then runs stratified 5-fold cross-validation for F1. See
[RESULTS.md](RESULTS.md).
