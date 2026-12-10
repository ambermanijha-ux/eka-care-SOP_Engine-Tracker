"""Apply the agents' GT-fix proposals with code guards.

For every proposed edit: `before` must be found at occurrence `occ` in the sheet GT, edits in a row must not
overlap, and edits whose category only allows form changes (spacing, joins, case, punctuation) must leave the
spoken content unchanged. Writes candidates.jsonl (every edit + guard result) and verify_<chunk>.txt (input for
the verification agents).

After verification, run with --final to build gt_fixed.jsonl from the accepted edits only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from spoken import spoken_projection  # noqa: E402

FORM_ONLY = {"SPACING", "JOIN", "SPLIT", "CASE", "PUNCT_END", "PUNCT_Q", "PUNCT_LIST"}
CHUNKS = ["GU_A", "GU_B", "TE_A", "TE_B", "TE_C"]


def find_occ(text, sub, occ):
    pos = -1
    for _ in range(max(1, int(occ or 1))):
        pos = text.find(sub, pos + 1)
        if pos < 0:
            return -1
    return pos


def apply_spans(text, spans):
    for s, e, new in sorted(spans, reverse=True):
        text = text[:s] + new + text[e:]
    return text


def load_proposals():
    props = {}
    for ch in CHUNKS:
        for line in (HERE / f"prop_{ch}.jsonl").read_text().splitlines():
            if line.strip():
                d = json.loads(line)
                d["chunk"] = ch
                props[d["id"]] = d
    return props


def check_edits(gt, edits):
    """Return [(edit, status, span)] where status is 'ok' or a rejection reason."""
    out, taken = [], []
    for ed in edits:
        s = find_occ(gt, ed["before"], ed.get("occ", 1))
        if s < 0:
            out.append((ed, "rejected: before not found at occ", None))
            continue
        e = s + len(ed["before"])
        if any(s < b and a < e for a, b in taken):
            out.append((ed, "rejected: overlaps another edit", None))
            continue
        span = (s, e, ed["after"])
        if ed["cat"] in FORM_ONLY:
            local = apply_spans(gt, [span])
            if spoken_projection(local) != spoken_projection(gt):
                out.append((ed, "rejected: form-only category changed spoken words", None))
                continue
        taken.append((s, e))
        out.append((ed, "ok", span))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", action="store_true")
    args = ap.parse_args()
    pairs = {json.loads(l)["id"]: json.loads(l) for l in (ROOT / "pairs.jsonl").read_text().splitlines()}
    props = load_proposals()
    missing = sorted(set(pairs) - set(props))
    if missing:
        print("rows without proposal:", missing)
    if args.final:
        return build_final(pairs, props)

    cands, views = [], {ch: [] for ch in CHUNKS}
    for rid, p in pairs.items():
        pr = props.get(rid, {"edits": [], "flags": [], "exclude": False, "chunk": None})
        gt = p["ground_truth"]
        checked = check_edits(gt, pr.get("edits", []))
        spans = [sp for _, st, sp in checked if st == "ok"]
        cand = apply_spans(gt, spans)
        v = views.get(pr["chunk"])
        if v is not None:
            v.append(f"### {rid} | reviewer={p['reviewer']} | dup_group={p['dup_group']}"
                     f"{' | PROPOSED EXCLUDE: ' + pr.get('exclude_why', '') if pr.get('exclude') else ''}")
            v.append(f"REVIEWER_COMMENT: {' '.join(str(p['reviewer_comment'] or '').split())}")
            v.append(f"ORIGINAL : {p['original']}")
            v.append(f"GT       : {gt}")
            v.append(f"GT_FIXED : {cand}")
        for i, (ed, st, sp) in enumerate(checked):
            ctx = ""
            if sp:
                ctx = gt[max(0, sp[0] - 40):sp[0]] + "⟦" + gt[sp[0]:sp[1]] + "⟧" + gt[sp[1]:sp[1] + 40]
            cands.append({"id": rid, "k": i, **ed, "guard": st, "context": ctx,
                          "spoken_change": bool(sp) and spoken_projection(apply_spans(gt, [sp])) != spoken_projection(gt)})
            if v is not None:
                tag = "" if st == "ok" else f"   [{st} - not applied]"
                sc = "  (CHANGES SPOKEN WORDS)" if cands[-1]["spoken_change"] else ""
                v.append(f"  E{i}: [{ed['cat']}] «{ed['before']}» → «{ed['after']}»{sc}{tag}")
                v.append(f"       context: {ctx}")
                v.append(f"       ref: {ed.get('ref', '')} | why: {ed.get('why', '')}")
        if v is not None:
            for f in pr.get("flags", []):
                v.append(f"  FLAG [{f.get('type')}] «{f.get('text')}»: {f.get('why')}")
            v.append("")
    (HERE / "candidates.jsonl").write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in cands) + "\n")
    for ch, lines in views.items():
        (HERE / f"verify_{ch}.txt").write_text("\n".join(lines))
    ok = sum(c["guard"] == "ok" for c in cands)
    print(f"edits proposed {len(cands)}, passed guards {ok}, rejected {len(cands) - ok}")
    for c in cands:
        if c["guard"] != "ok":
            print("  ", c["id"], c["cat"], c["guard"], "|", c["before"], "→", c["after"])


def build_final(pairs, props):
    verdicts = {}
    for f in sorted(HERE.glob("verdicts_*.jsonl")):
        for line in f.read_text().splitlines():
            if line.strip():
                d = json.loads(line)
                verdicts[(d["id"], d["k"])] = d
    extra = {}
    for line in (HERE / "missed_verified.jsonl").read_text().splitlines() if (HERE / "missed_verified.jsonl").exists() else []:
        if line.strip():
            d = json.loads(line)
            if d.get("verdict") == "accept":
                extra.setdefault(d["id"], []).append(d)
    out = []
    for rid, p in pairs.items():
        pr = props.get(rid, {"edits": [], "flags": []})
        gt = p["ground_truth"]
        edits = []
        for k, ed in enumerate(pr.get("edits", [])):
            v = verdicts.get((rid, k), {})
            if v.get("verdict") == "accept":
                edits.append({**ed, "verifier": v.get("comment", ""), "source": "proposer"})
            elif v.get("verdict") == "modify" and v.get("after") is not None:
                edits.append({**ed, "after": v["after"], "verifier": v.get("comment", ""), "source": "proposer (modified by verifier)"})
        for d in extra.get(rid, []):
            edits.append({"before": d["before"], "after": d["after"], "occ": d.get("occ", 1), "cat": d["cat"],
                          "ref": d.get("ref", ""), "why": d.get("why", ""), "verifier": d.get("comment", ""),
                          "source": "verifier (missed fix, checked by a third agent)"})
        checked = check_edits(gt, edits)
        applied = [ed | {"char_start": sp[0]} for ed, st, sp in checked if st == "ok"]
        dropped = [ed | {"guard": st} for ed, st, sp in checked if st != "ok"]
        excl_v = verdicts.get((rid, "exclude"), {})
        exclude = bool(pr.get("exclude")) and excl_v.get("verdict", "accept") == "accept"
        out.append({"id": rid, "gt_fixed": apply_spans(gt, [sp for _, st, sp in checked if st == "ok"]),
                    "changes": sorted(applied, key=lambda x: x["char_start"]), "dropped": dropped,
                    "flags": pr.get("flags", []), "exclude": exclude,
                    "exclude_why": pr.get("exclude_why", "") if exclude else ""})
    (HERE / "gt_fixed.jsonl").write_text("\n".join(json.dumps(o, ensure_ascii=False) for o in out) + "\n")
    n = sum(len(o["changes"]) for o in out)
    print(f"gt_fixed.jsonl: {len(out)} rows, {n} accepted changes, "
          f"{sum(bool(o['changes']) for o in out)} rows changed, {sum(o['exclude'] for o in out)} excluded")
    for o in out:
        for d in o["dropped"]:
            print("  dropped", o["id"], d["cat"], d["guard"], d["before"], "→", d["after"])


if __name__ == "__main__":
    main()
