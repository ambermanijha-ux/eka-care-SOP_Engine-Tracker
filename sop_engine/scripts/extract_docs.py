"""Extract the SOP and Retraining PDFs to plain text (text + tables) for building the rulebook.
-> docs_txt/Pulse_SOP.txt, docs_txt/Pulse_Annotator_Retraining.txt   (gitignored: confidential)
pdftotext is not required; pdfplumber is used. Indic glyph extraction is lossy (conjuncts), so
Indic examples in rules/rulebook.yaml were re-typed from the data where needed."""
import sys
from pathlib import Path
import pdfplumber
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from engine.llm import load_config
cfg = load_config()
out = ROOT / "docs_txt"; out.mkdir(exist_ok=True)
for key, name in (("sop_pdf", "Pulse_SOP.txt"), ("retraining_pdf", "Pulse_Annotator_Retraining.txt")):
    parts = []
    with pdfplumber.open(ROOT / cfg["paths"][key]) as pdf:
        for i, page in enumerate(pdf.pages, 1):
            parts.append(f"===== PAGE {i} =====\n" + (page.extract_text() or ""))
            for t in page.extract_tables():
                parts.append("\n".join(" | ".join(c or "" for c in row) for row in t))
    (out / name).write_text("\n".join(parts))
    print("wrote", out / name)
