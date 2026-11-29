# Re-labelling report (train + dev; test locked)

Rows checked: 321. Rows with at least one conflict: gu 41, te 23.

| lang | type | rule | count |
|---|---|---|---|
| gu | A | SUFFIX_JOIN_ENGLISH | 32 |
| gu | A | SUFFIX_JOIN_NATIVE | 10 |
| gu | A | SPLIT_EXCEPTIONS | 5 |
| gu | B | FILLER_AH_EH (gu: may stay) | 5 |
| gu | B | SPLIT_EXCEPTIONS (honorific stays separate) | 4 |
| gu | A | CAPS_MEDICAL | 3 |
| gu | A | SUFFIX_JOIN_BRACKET | 2 |
| gu | A | SENT_START_CAP | 1 |
| gu | A | BRACE_NUM_UNIT_SPACE | 1 |
| te | A | FILLER_AH_EH | 12 |
| te | A | CAPS_MEDICAL | 10 |
| te | A | SUFFIX_JOIN_ENGLISH | 5 |
| te | A | SPLIT_EXCEPTIONS | 1 |
| te | A | SENT_START_CAP | 1 |

Type A = the reviewer's SOP target still violates a QC-approved code rule (reviewer omission).
Type B = the reviewer made a change the QC answers rule out.
Full list + a random 25-row QC spot-check sample: `outputs/relabel_report.xlsx` (not committed).
