# Design

scamscan is a safety tool. Its pages should feel like a calm notice from a careful friend:
plain, readable on a small phone screen, and clear about what the model does not know.

## Principles

1. The verdict comes first, the reasons second, the limits third. Nothing else on the page
   competes with the verdict.
2. One accent colour, used only for "this looks like a scam". Safe results stay in ink.
3. Every number on the page or in the docs is produced by `scamscan eval` and can be
   reproduced from the public dataset.
4. Works with no network after the page loads. Nothing typed is sent anywhere.

## Tokens

| Role | Light | Dark | Use |
|---|---|---|---|
| paper | `#FAF9F6` | `#14161A` | background |
| ink | `#1B1D22` | `#ECEAE5` | text |
| muted | `#5B606B` | `#A2A6AF` | secondary text |
| rule | `#DAD7CF` | `#2C2F36` | hairlines, input borders |
| accent | `#B4372B` | `#E9806F` | scam verdict and the words that pushed it there |

No gradients, shadows, glows or emoji. Corners are 4 px. Spacing steps are 4, 8, 16, 24, 40 px.

## Type

Two families, both under the SIL Open Font License:

- **Fraunces** for the name and the verdict line.
- **IBM Plex Sans** for everything else, including the message box.

## Components

- Message box: full width, 1 px rule border, 16 px text.
- Verdict line: Fraunces 28 px; the scam score as a percentage next to it.
- Reasons: a list of the five words or word pairs that moved the score most, with their
  direction. Words pushing towards "scam" are underlined in the accent colour.
