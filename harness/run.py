"""Capture evidence for every (artifact, operator, magnitude) cell.

Usage: python harness/run.py [--only chair] [--ops floating,shadow] [--mags 0.2,0.4]
Writes evidence/<artifact>/<op>-<m>/{f1.png,f2.png,state.json}; clean runs use op "none", m 0.
"""
import argparse, json, pathlib, urllib.request
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
THREE_URL = 'https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js'
CACHE = ROOT / 'harness' / '.cache' / 'three.module.js'
OPS = ['floating', 'shadow', 'roughness', 'fov']
MAGS = [0.2, 0.4, 0.6, 0.8, 1.0]
SHOTS_MS = [1500, 3000]  # screenshot times after load


def three_patched():
    if not CACHE.exists():
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(THREE_URL, CACHE)
    return CACHE.read_text(encoding='utf8') + '\n' + (ROOT / 'harness' / 'inject.js').read_text(encoding='utf8')


def capture(browser, src, artifact, op, m, out):
    page = browser.new_page(viewport={'width': 960, 'height': 540})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script(f'globalThis.__3DAEL={json.dumps({"op": op, "m": m})};')
    page.route(THREE_URL, lambda r: r.fulfill(body=src, content_type='text/javascript', headers={'Access-Control-Allow-Origin': '*'}))
    page.goto((ROOT / 'corpus' / f'{artifact}.html').as_uri())
    page.wait_for_function('globalThis.__3DAEL_STATE !== undefined', timeout=20000)
    out.mkdir(parents=True, exist_ok=True)
    t = 0
    for i, ms in enumerate(SHOTS_MS, 1):
        page.wait_for_timeout(ms - t); t = ms
        page.screenshot(path=str(out / f'f{i}.png'))
    state = page.evaluate('globalThis.__3DAEL_STATE')
    state['errors'] = errors
    (out / 'state.json').write_text(json.dumps(state, indent=1))
    page.close()
    return state


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='')
    ap.add_argument('--ops', default=','.join(OPS))
    ap.add_argument('--mags', default=','.join(map(str, MAGS)))
    a = ap.parse_args()
    arts = a.only.split(',') if a.only else sorted(p.stem for p in (ROOT / 'corpus').glob('*.html'))
    cells = [('none', 0.0)] + [(o, float(m)) for o in a.ops.split(',') for m in a.mags.split(',')]
    src = three_patched()
    with sync_playwright() as p:
        # SwiftShader gives deterministic software WebGL in headless Chromium.
        browser = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        for art in arts:
            for op, m in cells:
                out = ROOT / 'evidence' / art / f'{op}-{m:g}'
                if (out / 'state.json').exists():
                    continue
                s = capture(browser, src, art, op, m, out)
                print(art, op, m, 'gap=%s fov=%s errors=%d' % (s.get('floorGap') and round(s['floorGap'], 3), s.get('fov'), len(s['errors'])), flush=True)
        browser.close()


if __name__ == '__main__':
    main()
