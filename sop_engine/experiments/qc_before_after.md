# Before / after the QC-approved rules (decision sheet 29 Nov 2026)

Same scoring for both columns. **Fix rate** = SOP errors the engine fixed. **Coverage** = fixed, or suggested / flagged at the error. Audio-flag items and QC 'not an error' items are excluded from precision, recall, fix rate and SOP coverage; audio flags have their own row.
Target **reviewer** = Batch-1 reviewer corrections (SOP only). Target **QC-updated** = reviewer target + the QC code rules the reviewer missed (circular for code rules; QC must confirm via the re-labelling report).

## dev (79 rows), target: reviewer

| lang | SOP errors | fix rate before → after | coverage before → after | precision before → after | audio flags covered (after) | identity lenient before → after |
|---|---|---|---|---|---|---|
| gu | 24 | 62.5% → **62.5%** | 75.0% → **75.0%** | 0.536 → 0.469 | 0/0 | 0.778 → 0.611 |
| te | 34 | 29.4% → **55.9%** | 79.4% → **85.3%** | 0.909 → 0.594 | 5/7 | 1.000 → 1.000 |
| all | 58 | 43.1% → **58.6%** | 77.6% → **81.0%** | 0.641 → 0.531 | 5/7 | 0.857 → 0.750 |

| lang | bucket | n | fixed | suggested/flagged | missed |
|---|---|---|---|---|---|
| gu | code | 19 | 13 | 2 | 4 |
| gu | llm | 5 | 2 | 1 | 2 |
| gu | audio_flag | 0 | 0 | 0 | 0 |
| te | code | 20 | 17 | 1 | 2 |
| te | llm | 14 | 2 | 9 | 3 |
| te | audio_flag | 7 | 0 | 5 | 2 |

Suggestions at an SOP error: 22/46; audio flags at an error: 16/59 (false-alarm check).

## dev (79 rows), target: QC-updated

| lang | SOP errors | fix rate before → after | coverage before → after | precision before → after | audio flags covered (after) | identity lenient before → after |
|---|---|---|---|---|---|---|
| gu | 37 | 56.8% → **75.7%** | 81.1% → **83.8%** | 0.750 → 0.875 | 0/0 | 0.778 → 0.611 |
| te | 37 | 27.0% → **62.2%** | 83.8% → **89.2%** | 0.909 → 0.719 | 5/7 | 1.000 → 1.000 |
| all | 74 | 41.9% → **68.9%** | 82.4% → **86.5%** | 0.795 → 0.797 | 5/7 | 0.857 → 0.750 |

| lang | bucket | n | fixed | suggested/flagged | missed |
|---|---|---|---|---|---|
| gu | code | 32 | 26 | 2 | 4 |
| gu | llm | 5 | 2 | 1 | 2 |
| gu | audio_flag | 0 | 0 | 0 | 0 |
| te | code | 24 | 21 | 1 | 2 |
| te | llm | 13 | 2 | 9 | 2 |
| te | audio_flag | 7 | 0 | 5 | 2 |

Suggestions at an SOP error: 27/46; audio flags at an error: 17/59 (false-alarm check).

## train (242 rows), target: reviewer

| lang | SOP errors | fix rate before → after | coverage before → after | precision before → after | audio flags covered (after) | identity lenient before → after |
|---|---|---|---|---|---|---|
| gu | 77 | 55.8% → **75.3%** | 87.0% → **83.1%** | 0.754 → 0.580 | 0/1 | 0.909 → 0.879 |
| te | 109 | 18.3% → **42.2%** | 72.5% → **74.3%** | 0.714 → 0.460 | 8/27 | 0.929 → 0.893 |
| all | 186 | 33.9% → **55.9%** | 78.5% → **78.0%** | 0.741 → 0.520 | 8/28 | 0.915 → 0.883 |

| lang | bucket | n | fixed | suggested/flagged | missed |
|---|---|---|---|---|---|
| gu | code | 57 | 47 | 3 | 7 |
| gu | llm | 20 | 11 | 3 | 6 |
| gu | audio_flag | 1 | 0 | 0 | 1 |
| te | code | 58 | 30 | 18 | 10 |
| te | llm | 51 | 16 | 17 | 18 |
| te | audio_flag | 27 | 0 | 8 | 19 |

Suggestions at an SOP error: 63/141; audio flags at an error: 36/126 (false-alarm check).

## train (242 rows), target: QC-updated

| lang | SOP errors | fix rate before → after | coverage before → after | precision before → after | audio flags covered (after) | identity lenient before → after |
|---|---|---|---|---|---|---|
| gu | 111 | 44.1% → **83.8%** | 87.4% → **89.2%** | 0.860 → 0.930 | 0/1 | 0.909 → 0.879 |
| te | 129 | 17.1% → **48.8%** | 75.2% → **79.1%** | 0.786 → 0.630 | 9/27 | 0.929 → 0.893 |
| all | 240 | 29.6% → **65.0%** | 80.8% → **83.8%** | 0.835 → 0.780 | 9/28 | 0.915 → 0.883 |

| lang | bucket | n | fixed | suggested/flagged | missed |
|---|---|---|---|---|---|
| gu | code | 90 | 81 | 3 | 6 |
| gu | llm | 21 | 12 | 3 | 6 |
| gu | audio_flag | 1 | 0 | 0 | 1 |
| te | code | 79 | 47 | 22 | 10 |
| te | llm | 50 | 16 | 17 | 17 |
| te | audio_flag | 27 | 0 | 9 | 18 |

Suggestions at an SOP error: 71/141; audio flags at an error: 40/126 (false-alarm check).

