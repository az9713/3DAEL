"""Check a 0.2.1 specification and judge record.

The JSON Schemas check shape. This script checks the door rule the schema
cannot say: a failed mandatory check fails the artifact, and a mandatory
check that was not passed leaves the verdict inconclusive.
"""
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SPEC_SCHEMA = json.loads((Path(__file__).resolve().parent / "artifact.schema.json").read_text(encoding="utf-8"))
JUDGE_SCHEMA = json.loads((Path(__file__).resolve().parent / "judge.schema.json").read_text(encoding="utf-8"))
GLOSSARY = json.loads((Path(__file__).resolve().parent / "glossary.json").read_text(encoding="utf-8"))
TERM_IDS = {entry["id"] for entry in GLOSSARY["entries"]}
VISUAL = {"geometry", "materials", "lighting", "composition", "art_direction", "spatial_coherence"}


def expected_verdict(specification: dict, record: dict) -> str:
    by_id = {}
    for row in specification["criteria"]:
        if row["id"] in by_id:
            raise SystemExit(f"duplicate criterion id {row['id']}")
        by_id[row["id"]] = row
    failed = False
    open_gate = False
    seen = set()
    for row in record["criteria"]:
        if row["id"] in seen:
            raise SystemExit(f"duplicate judge id {row['id']}")
        seen.add(row["id"])
        spec = by_id.get(row["id"])
        if spec is None:
            raise SystemExit(f"judge id {row['id']} is not in the specification")
        if not spec["mandatory"]:
            continue
        if row["status"] == "FAIL":
            failed = True
        elif row["status"] != "PASS":
            open_gate = True
    if failed:
        return "FAIL"
    if open_gate:
        return "INCONCLUSIVE"
    return "PASS"


def visual_evidence(specification: dict) -> None:
    for row in specification["criteria"]:
        if row["dimension"] not in VISUAL:
            continue
        if row["evidence"] == ["source_inspection"]:
            raise SystemExit(f"{row['id']} uses source inspection as its only evidence")


def known_terms(specification: dict) -> None:
    for row in specification["criteria"]:
        for term_id in row["term_ids"]:
            if term_id not in TERM_IDS:
                raise SystemExit(f"{row['id']} cites unknown term {term_id}")


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: python specifications/check_record.py SPEC.json JUDGE.json")
    specification = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    record = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    spec_errors = sorted(Draft202012Validator(SPEC_SCHEMA).iter_errors(specification), key=lambda e: list(e.path))
    judge_errors = sorted(Draft202012Validator(JUDGE_SCHEMA).iter_errors(record), key=lambda e: list(e.path))
    if spec_errors or judge_errors:
        for error in spec_errors + judge_errors:
            print(list(error.path), error.message)
        raise SystemExit(1)
    known_terms(specification)
    visual_evidence(specification)
    verdict = expected_verdict(specification, record)
    if record["verdict"] != verdict:
        raise SystemExit(f"verdict is {record['verdict']}, door rule says {verdict}")
    print(f"ok {record['verdict']}")


if __name__ == "__main__":
    main()
