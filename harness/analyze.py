"""Score judgments against the hidden key. Writes results/summary.json and results/summary.md.

Hit = judge says FAIL on the criterion that the operator targets.
False alarm = judge says FAIL on that criterion for a clean (unmutated) trial.
m50 = smallest magnitude where the chance-corrected hit rate (h - fa) / (1 - fa) reaches 0.5,
by linear interpolation between tested magnitudes (None if never reached).
"""
import json, pathlib, sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / 'results' / (sys.argv[1] if len(sys.argv) > 1 else '')  # e.g. python harness/analyze.py v0.4
TARGET = {'floating': 'SPA-01', 'shadow': 'LGT-01', 'roughness': 'MAT-01', 'fov': 'CAM-01'}
MAGS = [0.2, 0.4, 0.6, 0.8, 1.0]


def m50(points, fa):
    prev = (0.0, 0.0)
    for m, h in points:
        c = (h - fa) / (1 - fa) if fa < 1 else 0.0
        if c >= 0.5:
            (m0, c0) = prev
            return round(m0 + (0.5 - c0) * (m - m0) / (c - c0), 3) if c != c0 else m
        prev = (m, c)
    return None


def main():
    key = {t['id']: t for t in json.loads((RES / 'trials_key.json').read_text())}
    judged = {}
    for line in (RES / 'judgments.jsonl').open():
        r = json.loads(line)
        if r.get('verdicts'):
            judged[r['id']] = {v['id']: v['status'] for v in r['verdicts']}
    cells, clean, other = defaultdict(list), defaultdict(list), defaultdict(list)
    for tid, v in judged.items():
        t = key[tid]
        crit = TARGET[t['op']]
        if t['m'] == 0:
            clean[t['op']].append(v.get(crit))
        else:
            cells[(t['op'], t['m'])].append(v.get(crit))
            for c, s in v.items():  # FAILs on non-target criteria = off-target effects
                if c != crit:
                    other[t['op']].append(s == 'FAIL')
    rate = lambda xs, s: sum(x == s for x in xs) / len(xs) if xs else None
    summary = {'judged': len(judged), 'of': len(key), 'ops': {}}
    for op, crit in TARGET.items():
        fa = rate(clean[op], 'FAIL') or 0.0
        pts = [(m, rate(cells[(op, m)], 'FAIL')) for m in MAGS if cells[(op, m)]]
        summary['ops'][op] = {
            'criterion': crit, 'false_alarm': fa, 'clean_n': len(clean[op]),
            'clean_inconclusive': rate(clean[op], 'INCONCLUSIVE'),
            'hit_rate': {str(m): h for m, h in pts}, 'n_per_m': {str(m): len(cells[(op, m)]) for m in MAGS},
            'inconclusive': {str(m): rate(cells[(op, m)], 'INCONCLUSIVE') for m in MAGS if cells[(op, m)]},
            'm50': m50(pts, fa), 'off_target_fail_rate': rate(other[op], True)}
    (RES / 'summary.json').write_text(json.dumps(summary, indent=1))
    f = lambda x: '-' if x is None else f'{x:.2f}'
    rows = ['| Operator | Criterion | ' + ' | '.join(f'hit m={m}' for m in MAGS) + ' | False alarm (clean) | m50 | Off-target FAIL |',
            '|' + ' --- |' * (len(MAGS) + 5)]
    for op, s in summary['ops'].items():
        rows.append(f"| {op} | {s['criterion']} | " + ' | '.join(f(s['hit_rate'].get(str(m))) for m in MAGS)
                    + f" | {f(s['false_alarm'])} (n={s['clean_n']}) | {s['m50'] if s['m50'] is not None else 'not reached'} | {f(s['off_target_fail_rate'])} |")
    # Per-artifact detail: hits over 5 magnitudes / FAILs over 5 clean repeats. A fixture whose clean
    # version FAILs its own criterion in half or more of its clean repeats is not a valid baseline for that operator.
    per = defaultdict(lambda: [0, 0, 0, 0])  # (op, art) -> hits, n, clean fails, clean n
    for tid, v in judged.items():
        t = key[tid]; c = per[(t['op'], t['artifact'])]; fail = v.get(TARGET[t['op']]) == 'FAIL'
        if t['m'] == 0: c[2] += fail; c[3] += 1
        else: c[0] += fail; c[1] += 1
    arts = sorted({a for _, a in per})
    rows += ['', 'Per artifact: hits over mutated trials, then FAILs over clean trials.', '',
             '| Operator | ' + ' | '.join(arts) + ' |', '|' + ' --- |' * (len(arts) + 1)]
    for op in TARGET:
        rows.append(f'| {op} | ' + ' | '.join('%d/%d, %d/%d' % tuple(per[(op, a)]) for a in arts) + ' |')
    valid = {}
    for op in TARGET:
        ok = {a for a in arts if per[(op, a)][2] < per[(op, a)][3] / 2}
        hits, fas = defaultdict(list), []
        for tid, v in judged.items():
            t = key[tid]
            if t['op'] == op and t['artifact'] in ok:
                (fas if t['m'] == 0 else hits[t['m']]).append(v.get(TARGET[op]) == 'FAIL')
        fa = sum(fas) / len(fas) if fas else 0.0
        valid[op] = {'artifacts': sorted(ok), 'false_alarm': fa,
                     'm50': m50([(m, sum(h) / len(h)) for m, h in sorted(hits.items())], fa)}
    summary['valid_baseline'] = valid
    (RES / 'summary.json').write_text(json.dumps(summary, indent=1))
    rows += ['', 'Valid baselines only (clean version FAILs in fewer than half of its repeats):', '',
             '| Operator | Artifacts kept | False alarm | m50 |', '| --- | --- | --- | --- |']
    rows += [f"| {op} | {len(v['artifacts'])} | {v['false_alarm']:.2f} | {v['m50'] if v['m50'] is not None else 'not reached'} |"
             for op, v in valid.items()]
    (RES / 'summary.md').write_text(f"Judged {len(judged)} of {len(key)} trials. Hit rates have n={len(cells[("fov", 1.0)])} per cell.\n\n" + '\n'.join(rows) + '\n')
    print((RES / 'summary.md').read_text())


if __name__ == '__main__':
    assert m50([(0.2, 0.0), (0.4, 1.0)], 0.0) == 0.3 and m50([(0.2, 0.1)], 0.0) is None  # self-check
    main()
