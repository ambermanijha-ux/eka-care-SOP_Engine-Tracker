"""Debug run of the pipeline on a few TRAIN rows (never dev/test). Prints full traces."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from engine.llm import LLM, load_config
from engine.pipeline import process
cfg = load_config(); llm = LLM(cfg)
rows = {r['row']: r for r in map(json.loads, open(ROOT / 'data/labeled/rows_labeled.jsonl'))}
ids = [int(x) for x in sys.argv[1:]]
assert all(rows[i]['split'] == 'train' for i in ids), "smoke runs are train-only"
outs = llm.map(lambda i: (rows[i], process(rows[i]['input'], rows[i]['lang'], llm, cfg, tag='smoke')), ids)
for r, o in outs:
    print('=' * 20, r['row'], r['lang'], 'verdict', o['verdict'], '(gold row verdict', r['verdict'] + ')', 'cost %.4f' % o['cost_usd'])
    print('IN :', r['input'][:400]); print('OUT:', o['text'][:400]); print('TGT:', r['sop_target_clean'][:400])
    for e in o['edits']: print('  +', e['stage'], e['rule_id'], repr(e['before']), '->', repr(e['after']))
    for x in o['log']['rejected']:
        e = x['edit'] if isinstance(x['edit'], dict) else {}
        print('  -', x['stage'], x['reason'], repr(e.get('rule_id')), repr(e.get('before')), '->', repr(e.get('after')))
    for j in o['log']['judge']: print('  J', j['decision'], j['edit']['rule_id'], repr(j['edit']['before']), '->', repr(j['edit']['after']), '|', j['reason'])
    print('  review:', o['review']); print('  errors:', o['log'].get('errors')); print('  retry:', [(x['stage'], x['hints'], len(x['kept'])) for x in o['log']['retry']])
print(llm.run_stats)
