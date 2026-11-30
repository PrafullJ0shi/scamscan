# Results

All numbers come from `scamscan eval` (written to [metrics.json](metrics.json)) and
`scamscan probe examples/probe.tsv`, run on 1 December 2026 with scikit-learn 1.9.1 on Python 3.13.

## Held-out test (1,115 messages, 149 spam)

| Metric | Value |
|---|---|
| Accuracy | 0.991 |
| Precision (spam) | 0.986 |
| Recall (spam) | 0.946 |
| F1 (spam) | 0.966 |
| ROC AUC | 0.996 |
| 5-fold CV F1 | 0.966 ± 0.010 |

Confusion matrix: 964 ordinary messages kept, 2 wrongly flagged; 141 spam caught, 8 missed.

## A harder check: 14 messages written for this project

The dataset is from around 2012 and mostly UK prize and ringtone spam. To see how it copes
with newer patterns, I wrote 14 short messages in the style of current scams and ordinary
texts ([examples/probe.tsv](../examples/probe.tsv)). This is a small, hand-written sanity
check, not a benchmark.

Result: 9 of 14 correct.

| Missed | Why it is hard |
|---|---|
| "Mom I lost my phone, this is my new number, please send 5000 urgently" (7.2%) | no link, no prize words; reads like a family text |
| "Work from home job, earn 3000 daily by liking videos..." (11.3%) | job scams are not in the 2012 data |
| "Hi, I am from the courier office. A package in your name has illegal items..." (17.6%) | impersonation without a link or amount |
| "Your OTP for login is 482913. Do not share it with anyone." flagged at 66.6% | long number plus "your", common in spam |
| "Rs 450 debited from your account... Call your branch." flagged at 85.0% | real bank alerts look like spam to this model |

The honest summary: it is good at the classic prize, link and premium-number spam it was
trained on, and weak on impersonation and job scams. More recent labelled data is the main
item on the [roadmap](ROADMAP.md).
