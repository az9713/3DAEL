"""Check a 0.2.1 specification and judge record.

Prefer the installed command: 3dael check SPEC.json JUDGE.json
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from threedael.library import CheckError, check_pair, read_json


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: python specifications/check_record.py SPEC.json JUDGE.json")
    try:
        verdict = check_pair(read_json(sys.argv[1]), read_json(sys.argv[2]))
    except CheckError as exc:
        print(exc, file=sys.stderr)
        raise SystemExit(1) from exc
    print(f"ok {verdict}")


if __name__ == "__main__":
    main()
