"""Export three transcript columns and score both hypotheses against literal ground truth."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path

from openpyxl import Workbook, load_workbook
from rapidfuzz.distance import Levenshtein

INPUT_COLUMNS = ("2une_transcripts", "engine_transcript", "ground_truth", "language", "excluded")
OUTPUT_COLUMNS = ("2une transcript(Original)", "After sop engine", "ground truth")


@dataclass
class Score:
    rows: int = 0
    reference_words: int = 0
    reference_characters: int = 0
    original_word_errors: int = 0
    after_word_errors: int = 0
    original_character_errors: int = 0
    after_character_errors: int = 0

    def add(self, reference_words, reference, original_scores, after_scores):
        self.rows += 1
        self.reference_words += len(reference_words)
        self.reference_characters += len(reference)
        self.original_word_errors += original_scores[0]
        self.original_character_errors += original_scores[1]
        self.after_word_errors += after_scores[0]
        self.after_character_errors += after_scores[1]

    def summary(self):
        return {
            **asdict(self),
            "original_wer": self.original_word_errors / self.reference_words,
            "after_wer": self.after_word_errors / self.reference_words,
            "original_cer": self.original_character_errors / self.reference_characters,
            "after_cer": self.after_character_errors / self.reference_characters,
        }


def compare(source: Path, destination: Path) -> dict:
    workbook = load_workbook(source, read_only=True, data_only=True)
    try:
        rows = workbook.active.values
        header = next(rows)
        missing = [name for name in INPUT_COLUMNS if name not in header]
        if missing:
            raise ValueError(f"Missing columns: {', '.join(missing)}")
        indices = [header.index(name) for name in INPUT_COLUMNS]
        output = Workbook()
        sheet = output.active
        sheet.title = "Transcript comparison"
        sheet.append(OUTPUT_COLUMNS)
        sheet.freeze_panes = "A2"
        for column in "ABC":
            sheet.column_dimensions[column].width = 65

        all_scores = defaultdict(Score)
        eligible_scores = defaultdict(Score)
        total_rows = missing_reference_rows = excluded_with_reference = 0
        for row in rows:
            original, after, reference, language, excluded = (row[i] for i in indices)
            total_rows += 1
            for col, value in enumerate((original, after, reference), 1):
                cell = sheet.cell(total_rows + 1, col, value)
                if isinstance(value, str):
                    # Preserve verbatim text, including strings beginning with '='.
                    cell.data_type = "s"

            ref = str(reference) if reference is not None else ""
            ref_words = ref.split()
            if not ref_words:
                missing_reference_rows += 1
                continue

            def distance(value):
                text = str(value) if value is not None else ""
                return Levenshtein.distance(ref_words, text.split()), Levenshtein.distance(ref, text)

            before_scores, after_scores = distance(original), distance(after)
            excluded_with_reference += bool(excluded)
            for group in ("overall", str(language or "unknown")):
                all_scores[group].add(ref_words, ref, before_scores, after_scores)
                if not excluded:
                    eligible_scores[group].add(ref_words, ref, before_scores, after_scores)
    finally:
        workbook.close()

    sheet.auto_filter.ref = sheet.dimensions
    # Do not overwrite any existing workbook, including the source.
    with destination.open("xb") as stream:
        output.save(stream)
    return {
        "total_rows": total_rows,
        "missing_reference_rows": missing_reference_rows,
        "excluded_with_reference": excluded_with_reference,
        "all_nonblank_references": {k: v.summary() for k, v in all_scores.items()},
        "qc_eligible_nonblank_references": {k: v.summary() for k, v in eligible_scores.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Batch 1 SOP engine export")
    parser.add_argument("destination", type=Path, help="New three-column Excel workbook")
    args = parser.parse_args()
    print(json.dumps(compare(args.source, args.destination), indent=2))


if __name__ == "__main__":
    main()