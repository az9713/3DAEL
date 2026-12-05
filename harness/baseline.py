"""Baseline gate: judge each scene's clean screenshots N times; a valid fixture PASSes its criterion.

Usage: python harness/baseline.py gears,lamp --criterion LGT-01 --n 5 [--tag iter1]
Appends to results/baseline_check.jsonl and prints the PASS count per scene.
"""
import argparse, json, shutil, threading, types
from concurrent.futures import ThreadPoolExecutor
import judge

ap = argparse.ArgumentParser()
ap.add_argument('arts')
ap.add_argument('--criterion', default='LGT-01')
ap.add_argument('--n', type=int, default=5)
ap.add_argument('--tag', default='')
a = ap.parse_args()
trials = []
for art in a.arts.split(','):
    for i in range(a.n):
        tid = f'B-{art}-{i}'
        d = judge.ROOT / 'trials' / tid
        d.mkdir(parents=True, exist_ok=True)  # folder holds only a.png/b.png, like a blind trial
        src = judge.ROOT / 'evidence' / art / 'none-0'
        shutil.copy(src / 'f1.png', d / 'a.png'); shutil.copy(src / 'f2.png', d / 'b.png')
        trials.append({'id': tid, 'artifact': art})
path = judge.RES / 'baseline_check.jsonl'
lock, text, args = threading.Lock(), judge.prompt(), types.SimpleNamespace(model='sonnet')
tmp = judge.RES / '.baseline_tmp.jsonl'
with tmp.open('w') as out, ThreadPoolExecutor(2) as ex:
    list(ex.map(lambda t: judge.judge(t, args, text, lock, out), trials))
res = {}
with path.open('a') as out:
    for line in tmp.open():
        r = json.loads(line); art = r['id'].split('-')[1]
        st = {v['id']: v['status'] for v in r.get('verdicts') or []}.get(a.criterion)
        res.setdefault(art, []).append(st)
        out.write(json.dumps({'tag': a.tag, 'artifact': art, 'criterion': a.criterion, 'status': st}) + '\n')
tmp.unlink()
for art, s in res.items():
    print(art, f"{s.count('PASS')}/{len(s)} PASS", s)
