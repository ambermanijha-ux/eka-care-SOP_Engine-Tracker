"""Checkpoint tables: SOP/AUDIO hunk counts per category x language, 25-hunk spot-check (train+dev only)."""
import collections, json, random
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
H = [json.loads(l) for l in open(ROOT / 'data/labeled/hunks.jsonl')]
c = collections.defaultdict(collections.Counter); tot = collections.Counter()
lines = ["| class | category | gu | te | total |", "|---|---|---|---|---|"]
for h in H:
    c[('SOP' if h['label'] in ('SOP', 'MIXED') else 'AUDIO', h['category'])][h['lang']] += 1
for (lab, cat), v in sorted(c.items(), key=lambda x: (x[0][0] != 'SOP', -sum(x[1].values()))):
    lines.append(f"| {lab} | {cat} | {v['gu']} | {v['te']} | {v['gu'] + v['te']} |"); tot[(lab, 'gu')] += v['gu']; tot[(lab, 'te')] += v['te']
for lab in ['SOP', 'AUDIO']:
    lines.append(f"| **{lab} total** | | {tot[(lab, 'gu')]} | {tot[(lab, 'te')]} | {tot[(lab, 'gu')] + tot[(lab, 'te')]} |")
lines.append(f"\nMIXED (counted as SOP): {sum(h['label'] == 'MIXED' for h in H)}; heuristic-labelled {sum(h['how'].startswith('heur') for h in H)}, GPT-labelled {sum(h['how'] == 'llm' for h in H)}")
(ROOT / 'experiments/hunk_stats.md').write_text('\n'.join(lines)); print('\n'.join(lines))
random.seed(7)
S = random.sample([h for h in H if h['split'] in ('train', 'dev')], 25)
esc = lambda s: (s or '∅').replace('|', '\\|')
out = ["| # | row | lang | annotator → reviewer GT | label | rule_id | how | sop_text |", "|---|---|---|---|---|---|---|---|"]
for i, h in enumerate(S, 1):
    out.append(f"| {i} | {h['row']} | {h['lang']} | `{esc(h['src_text'])}` → `{esc(h['tgt_text'])}` | {h['label']} | {h['rule_id']} | {h['how'].split(':')[0]} | {esc(h['sop_text']) if h['label'] == 'MIXED' else ''} |")
(ROOT / 'experiments/spotcheck_25_hunks.md').write_text('\n'.join(out)); print('\n'.join(out))
