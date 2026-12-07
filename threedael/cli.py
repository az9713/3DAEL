"""Command line for 3DAEL 0.2.1."""
import argparse
import json
import sys

from threedael.library import (
    CheckError,
    check_pair,
    get_term,
    read_json,
    search_terms,
    validate_judge,
    validate_specification,
)


def _print_json(payload) -> None:
    print(json.dumps(payload, indent=2))


def cmd_terms(args: argparse.Namespace) -> int:
    hits = search_terms(args.query, limit=args.limit)
    if args.json:
        _print_json(hits)
        return 0
    if not hits:
        print("no terms")
        return 0
    for hit in hits:
        alias = f" alias of {hit['alias_of']}" if hit["alias_of"] else ""
        print(f"{hit['id']}  {hit['term']}  [{hit['role']}]{alias}")
        print(f"  {hit['gloss']}")
    return 0


def cmd_term(args: argparse.Namespace) -> int:
    entry = get_term(args.term_id)
    if entry is None:
        print(f"unknown term {args.term_id}", file=sys.stderr)
        return 1
    _print_json(entry)
    return 0


def cmd_validate_spec(args: argparse.Namespace) -> int:
    errors = validate_specification(read_json(args.path))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("ok specification")
    return 0


def cmd_validate_judge(args: argparse.Namespace) -> int:
    errors = validate_judge(read_json(args.path))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("ok judge record")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    try:
        verdict = check_pair(read_json(args.spec), read_json(args.judge))
    except CheckError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"ok {verdict}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="3dael", description="Use the 3DAEL 0.2.1 specification from the shell.")
    sub = parser.add_subparsers(dest="command", required=True)

    terms = sub.add_parser("terms", help="Find glossary ids by word.")
    terms.add_argument("query")
    terms.add_argument("--limit", type=int, default=20)
    terms.add_argument("--json", action="store_true")
    terms.set_defaults(func=cmd_terms)

    term = sub.add_parser("term", help="Show one glossary entry.")
    term.add_argument("term_id")
    term.set_defaults(func=cmd_term)

    spec = sub.add_parser("validate-spec", help="Check a specification file.")
    spec.add_argument("path")
    spec.set_defaults(func=cmd_validate_spec)

    judge = sub.add_parser("validate-judge", help="Check a judge record file.")
    judge.add_argument("path")
    judge.set_defaults(func=cmd_validate_judge)

    check = sub.add_parser("check", help="Apply the door rule to a specification and a judge record.")
    check.add_argument("spec")
    check.add_argument("judge")
    check.set_defaults(func=cmd_check)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
