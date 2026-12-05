"""Run the blind judge over 400 trials with Claude Code on the user's subscription (no API key).

Usage: python harness/judge.py [--model sonnet] [--workers 2] [--limit N]
Each trial folder trials/Txxx/ holds only a.png and b.png, so the judge cannot see the
defect label. The label key is results/trials_key.json. Verdicts append to results/judgments.jsonl.
"""
import argparse, json, os, pathlib, random, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
OPS = ['floating', 'shadow', 'roughness', 'fov']
MAGS = [0.2, 0.4, 0.6, 0.8, 1.0]
RES = ROOT / 'results'
REPS = 1  # set by --reps; each cell is judged REPS times (repeats re-judge the same screenshots)
PREFIX = ''
SCHEMA = {
    'type': 'object', 'required': ['verdicts'],
    'properties': {'verdicts': {'type': 'array', 'items': {
        'type': 'object', 'required': ['id', 'status', 'observed_symptom', 'confidence'],
        'properties': {
            'id': {'enum': ['SPA-01', 'LGT-01', 'MAT-01', 'CAM-01']},
            'status': {'enum': ['PASS', 'FAIL', 'INCONCLUSIVE']},
            'observed_symptom': {'type': 'string'},
            'confidence': {'enum': ['low', 'medium', 'high']}}}}}}


def build_trials():
    """200 mutated trials (10 artifacts x 4 ops x 5 magnitudes) + 200 clean repeats, shuffled with seed 3."""
    key_path = RES / 'trials_key.json'
    if key_path.exists():
        return json.loads(key_path.read_text())
    arts = sorted(p.stem for p in (ROOT / 'corpus').glob('*.html'))
    cells = [(a, o, m) for a in arts for o in OPS for m in MAGS] * REPS
    trials = [dict(artifact=a, op=o, m=m, cell=f'{o}-{m:g}') for a, o, m in cells]
    trials += [dict(artifact=a, op=o, m=0.0, cell='none-0', paired_m=m) for a, o, m in cells]
    random.Random(3).shuffle(trials)
    for i, t in enumerate(trials):
        t['id'] = f'{PREFIX}T{i:04d}'
        d = ROOT / 'trials' / t['id']
        d.mkdir(parents=True, exist_ok=True)
        src = ROOT / 'evidence' / t['artifact'] / t['cell']
        shutil.copy(src / 'f1.png', d / 'a.png')
        shutil.copy(src / 'f2.png', d / 'b.png')
    RES.mkdir(parents=True, exist_ok=True)
    key_path.write_text(json.dumps(trials, indent=1))
    return trials


def prompt():
    verifier = (ROOT / 'judges' / 'independent-verifier.md').read_text(encoding='utf8')
    contract = json.loads((ROOT / 'harness' / 'contract.json').read_text())
    crit = '\n'.join(f"- {c['id']} ({c['dimension']}): {c['requirement']}. Test: {c['test']}." for c in contract['criteria'])
    return (f"{verifier}\n\nRead the two files a.png and b.png in the current directory. They are screenshots of one "
            f"interactive 3D web artifact, 960x540, taken about 1.5 s and 3.0 s after load. No interaction trace or "
            f"source is available. The primary subject is the main object on the floor.\n\nCriteria:\n{crit}\n\n"
            f"Return one verdict per criterion (PASS, FAIL or INCONCLUSIVE). Judge only what the images show.")


def judge(t, args, text, lock, out):
    env = {k: v for k, v in os.environ.items() if k != 'ANTHROPIC_API_KEY'}  # force subscription auth
    cmd = ['claude', '-p', text, '--model', args.model, '--tools', 'Read', '--allowedTools', 'Read',
           '--output-format', 'json', '--json-schema', json.dumps(SCHEMA), '--setting-sources', '',
           '--strict-mcp-config', '--no-session-persistence']
    t0 = time.time()
    p = subprocess.run(cmd, cwd=ROOT / 'trials' / t['id'], env=env, capture_output=True, text=True, encoding='utf8', timeout=600)
    rec = {'id': t['id'], 'seconds': round(time.time() - t0, 1), 'model': args.model}
    try:
        r = json.loads(p.stdout)
        rec['verdicts'] = r.get('structured_output', {}).get('verdicts')
        rec['is_error'] = r.get('is_error')
        rec['usage'] = r.get('usage')
    except json.JSONDecodeError:
        rec['error'] = (p.stdout + p.stderr)[-500:]
    with lock:
        out.write(json.dumps(rec) + '\n'); out.flush()
        print(rec['id'], rec['seconds'], 'ok' if rec.get('verdicts') else 'FAILED', flush=True)


def main():
    import threading
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', default='sonnet')
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--reps', type=int, default=1)
    ap.add_argument('--run', default='', help='results subfolder, e.g. v0.4')
    a = ap.parse_args()
    global RES, REPS, PREFIX
    REPS = a.reps
    if a.run:
        RES, PREFIX = ROOT / 'results' / a.run, a.run.replace('.', '') + '-'
    trials = build_trials()
    jpath = RES / 'judgments.jsonl'
    done = {r['id'] for r in map(json.loads, jpath.open()) if r.get('verdicts')} if jpath.exists() else set()
    todo = [t for t in trials if t['id'] not in done][: a.limit or None]
    text, lock = prompt(), threading.Lock()
    with jpath.open('a') as out, ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(lambda t: judge(t, a, text, lock, out), todo))


if __name__ == '__main__':
    main()
