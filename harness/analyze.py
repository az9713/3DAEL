"""Score judgments against the hidden key. Writes results/summary.json and results/summary.md.

Hit = judge says FAIL on the criterion that the operator targets.
False alarm = judge says FAIL on that criterion for a clean (unmutated) trial.
m50 = smallest magnitude where the chance-corrected hit rate (h - fa) / (1 - fa) reaches 0.5,
by linear interpolation between tested magnitudes (None if never reached).
"""
import json, pathlib, sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / 'results'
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
    (RES / 'summary.md').write_text(f"Judged {len(judged)} of {len(key)} trials. Hit rates have n=10 per cell.\n\n" + '\n'.join(rows) + '\n')
    print((RES / 'summary.md').read_text())


if __name__ == '__main__':
    assert m50([(0.2, 0.0), (0.4, 1.0)], 0.0) == 0.3 and m50([(0.2, 0.1)], 0.0) is None  # self-check
    main()
